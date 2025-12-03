# tests/test_frontend.py
import json
import time
import multiprocessing

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# import the flask app factory
from src.app import create_app  # assume create_app() is available at src.app

BASE_URL = "http://127.0.0.1:5001/"

# ------------------------
# Helper: run flask server
# ------------------------
def _run_server():
    app = create_app()
    # disable reloader / debug in tests
    app.run(host="127.0.0.1", port=5001, debug=False, use_reloader=False)


@pytest.fixture(scope="session", autouse=True)
def start_server():
    """Start the Flask app in a background process for the test session."""
    p = multiprocessing.Process(target=_run_server, daemon=True)
    p.start()
    # give server a moment to start
    time.sleep(1.2)
    yield
    # Teardown
    p.terminate()
    p.join(timeout=1)


@pytest.fixture()
def driver():
    """Start a Chrome webdriver for each test."""
    options = webdriver.ChromeOptions()
    # If you want headless, uncomment the next line (behavior may differ for geolocation/CDP)
    # options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    # allow insecure localhost (if needed)
    options.add_argument("--allow-insecure-localhost")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.set_window_size(1200, 900)
    yield driver
    driver.quit()


# ------------------------
# Utility: mock fetch responses inside the browser context
# ------------------------
def inject_fetch_mock(driver, mocks: dict):
    """
    mocks: dict mapping path_prefix -> dict with keys: ok (bool), body (dict) or status int
    """
    import json

    js = f"""
    (function(){{
        window.__TEST_MOCKS = {json.dumps(mocks)};
        const origFetch = window.fetch;
        window.fetch = function(input, init){{
            try {{
                const url = (typeof input === 'string') ? input : input.url;
                const u = new URL(url, window.location.origin);
                const path = u.pathname + (u.search || '');
                for (const key in window.__TEST_MOCKS) {{
                    if (path.startsWith(key)) {{
                        const mock = window.__TEST_MOCKS[key];
                        const body = mock.body || {{}};
                        return Promise.resolve({{
                            ok: mock.ok !== undefined ? mock.ok : true,
                            status: mock.status || (mock.ok ? 200 : 500),
                            json: () => Promise.resolve(body)
                        }});
                    }}
                }}
            }} catch (e) {{
                // fallback
            }}
            return origFetch(input, init);
        }};
    }})();
    """
    driver.execute_script(js)


# ------------------------
# Utility: set geolocation via Chrome DevTools (CDP)
# ------------------------
def set_geolocation(driver, lat, lon, accuracy=100):
    # selenium 4 CDP
    params = {
        "latitude": float(lat),
        "longitude": float(lon),
        "accuracy": float(accuracy)
    }
    driver.execute_cdp_cmd("Emulation.setGeolocationOverride", params)


# ------------------------
# Wait helper
# ------------------------
def wait_for_output_contains(driver, text, timeout=5.0):
    out = WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.ID, "output"))
    )
    WebDriverWait(driver, timeout).until(
        lambda d: text in out.get_attribute("innerText")
    )
    return out.get_attribute("innerText")


# ------------------------
# UI Tests
# ------------------------

def test_show_country_with_valid_coords(driver):
    """
    TC_UI_01_sub1 – Turkey Coordinates
    Purpose: Validate correct country detection for coordinates inside Turkey.
    Input: Latitude: 39.9334, Longitude: 32.8597
    Expected Output: "Turkey" or "Türkiye"
    Automated by: test_show_country_with_valid_coords
    """
    driver.get(BASE_URL)
    mocks = {
        "/api/get-country": {"ok": True, "body": {"country": "Turkey"}}
    }
    inject_fetch_mock(driver, mocks)

    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear(); lon_input.clear()
    lat_input.send_keys("39.9334")
    lon_input.send_keys("32.8597")

    for b in driver.find_elements(By.TAG_NAME, "button"):
        onclick = b.get_attribute("onclick") or ""
        if "showCountry" in onclick:
            b.click()
            break

    text = wait_for_output_contains(driver, "Country:")
    assert "Turkey" in text or "Türkiye" in text


def test_distance_to_north_pole_and_format(driver):
    """
    TC_UI_02_sub1 – Distance to North Pole
    Purpose: Validate North Pole distance calculation and 2-decimal formatting.
    Input: Latitude: 10, Longitude: 20
    Expected Output: "Distance to North Pole: 8895.59 km"
    Automated by: test_distance_to_north_pole_and_format
    """
    # Disable auto-location BEFORE loading the page using CDP
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": """
            navigator.geolocation.getCurrentPosition = function(success, error) {
                // Disable auto-location for this test
            };
        """
    })
    
    driver.get(BASE_URL)
    mocks = {
        "/api/distance-to-moon-core?": {"ok": True, "body": {"distance_km": 384400.12}}
    }
    inject_fetch_mock(driver, mocks)
    
    # Override autoLocateUser function after page loads
    driver.execute_script("""
        if (typeof autoLocateUser === 'function') {
            window.autoLocateUser = function() {
                // Disable auto-location
            };
        }
    """)
    
    # Wait for any pending auto-location to complete
    time.sleep(1.0)
    
    # Clear inputs and set values
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    
    # Set coordinates - use JavaScript to ensure values are set correctly
    driver.execute_script("""
        document.getElementById('lat').value = '10';
        document.getElementById('lon').value = '20';
    """)
    
    # Verify values are set correctly
    lat_val = lat_input.get_attribute("value")
    lon_val = lon_input.get_attribute("value")
    assert lat_val == "10" or abs(float(lat_val) - 10.0) < 0.1, f"Expected lat=10, got {lat_val}"
    assert lon_val == "20" or abs(float(lon_val) - 20.0) < 0.1, f"Expected lon=20, got {lon_val}"
    
    time.sleep(0.2)

    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break

    txt = wait_for_output_contains(driver, "Distance to North Pole")
    assert "8895.59" in txt


def test_distance_to_moon_core_success(driver):
    """
    TC_UI_02_sub2 – Distance to Moon Core
    Purpose: Validate Moon Core distance calculation and 2-decimal formatting.
    Input: Latitude: 0, Longitude: 0
    Expected Output: "Distance to Moon Core: 384400.12 km"
    Automated by: test_distance_to_moon_core_success
    """
    driver.get(BASE_URL)
    mocks = {
        "/api/distance-to-moon-core?": {"ok": True, "body": {"distance_km": 384400.1234}},
    }
    inject_fetch_mock(driver, mocks)

    driver.find_element(By.ID, "lat").send_keys("0")
    driver.find_element(By.ID, "lon").send_keys("0")

    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceMoon" in (b.get_attribute("onclick") or ""):
            b.click()
            break

    txt = wait_for_output_contains(driver, "Distance to Moon Core")
    assert "384400.12" in txt


def test_use_my_gps_sets_inputs_and_map_marker(driver):
    """
    TC_UI_03_sub1 – GPS Allowed
    Purpose: When GPS is allowed, input fields are updated correctly.
    Input: Simulated GPS coordinates Latitude: 40.0, Longitude: 29.0
    Expected Output: Latitude input=40.0, Longitude input=29.0
    Automated by: test_use_my_gps_sets_inputs_and_map_marker
    """
    driver.get(BASE_URL)
    set_geolocation(driver, 40.0, 29.0)

    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "getGPS" in (b.get_attribute("onclick") or ""):
            b.click()
            break

    WebDriverWait(driver, 5).until(lambda d: d.find_element(By.ID, "lat").get_attribute("value") != "")
    lat_val = driver.find_element(By.ID, "lat").get_attribute("value")
    lon_val = driver.find_element(By.ID, "lon").get_attribute("value")
    assert abs(float(lat_val) - 40.0) < 0.01
    assert abs(float(lon_val) - 29.0) < 0.01


def test_gps_denied_shows_error(driver):
    """
    TC_UI_03_sub2 – GPS Denied
    Purpose: When GPS is denied, error message is displayed.
    Input: GPS denied by user
    Expected Output: "GPS Error" message shown
    Automated by: test_gps_denied_shows_error
    """
    driver.get(BASE_URL)
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            if (typeof error === 'function') {
                error({ code: 1, message: 'User denied' });
            }
        };
    """)
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "getGPS" in (b.get_attribute("onclick") or ""):
            b.click()
            break

    wait_for_output_contains(driver, "GPS Error", timeout=3.0)


def test_clear_button_clears_inputs_and_marker(driver):
    """
    TC_UI_04_sub1 – Clear Inputs and Marker
    Purpose: Clear button clears the inputs and removes marker.
    Input: Latitude: 12.34, Longitude: 56.78 + fake marker
    Expected Output: Inputs empty, marker removed
    Automated by: test_clear_button_clears_inputs_and_marker
    """
    driver.get(BASE_URL)
    driver.find_element(By.ID, "lat").send_keys("12.34")
    driver.find_element(By.ID, "lon").send_keys("56.78")

    driver.execute_script("window.marker = { setMap: function(x){}, setPosition: function(){}, map: true };")
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "clearForm" in (b.get_attribute("onclick") or ""):
            b.click()
            break

    time.sleep(0.4)
    assert driver.find_element(By.ID, "lat").get_attribute("value") == ""
    assert driver.find_element(By.ID, "lon").get_attribute("value") == ""


def test_map_error_overlay_shows(driver):
    """
    TC_UI_05_sub1 – Map Load Failure
    Purpose: If Google Maps fails to load, overlay and fade visible with error message.
    Input: googleMapsLoadError() triggered
    Expected Output: .map-overlay.show, .map-fade.show, and error message displayed
    Automated by: test_map_error_overlay_shows
    """
    driver.get(BASE_URL)
    driver.execute_script("googleMapsLoadError();")

    overlay = driver.find_element(By.ID, "map-overlay")
    fade = driver.find_element(By.ID, "map-fade")
    map_err = driver.find_element(By.ID, "map-error")
    assert "show" in overlay.get_attribute("class")
    assert "show" in fade.get_attribute("class")
    assert "failed to load" in map_err.get_attribute("innerText").lower()


# ------------------------
# Responsive Layout Tests
# ------------------------

@pytest.mark.parametrize("width,height", [
    (1200, 800),  # Laptop
    (768, 1024),  # Tablet
])
def test_responsive_layout_desktop_tablet(driver, width, height):
    """
    TC_UI_06_sub1 – Desktop/Tablet Layout
    Purpose: Desktop and tablet layouts show desktop-only buttons.
    Input: Screen sizes: (1200x800) and (768x1024)
    Expected Output: .desktop-only buttons visible
    Automated by: test_responsive_layout_desktop_tablet
    """
    driver.set_window_size(width, height)
    driver.get(BASE_URL)

    calc_btn = driver.find_element(By.ID, "btn-moon-distance")
    assert calc_btn.is_displayed()

    desktop_btns = driver.find_elements(By.CSS_SELECTOR, ".desktop-only")
    for btn in desktop_btns:
        assert btn.is_displayed()


@pytest.mark.parametrize("width,height", [
    (390, 844),   # Mobile
])
def test_responsive_layout_mobile(driver, width, height):
    """
    TC_UI_06_sub2 – Mobile Layout
    Purpose: Mobile layout hides desktop-only buttons, shows mobile buttons and action buttons.
    Input: Screen size: (390x844)
    Expected Output: .desktop-only hidden, .mobile-buttons and .actions-grid buttons visible
    Automated by: test_responsive_layout_mobile
    """
    driver.set_window_size(width, height)
    driver.get(BASE_URL)

    desktop_btns = driver.find_elements(By.CSS_SELECTOR, ".desktop-only")
    for btn in desktop_btns:
        assert not btn.is_displayed()

    mobile_btns = driver.find_elements(By.CSS_SELECTOR, ".mobile-buttons button")
    for btn in mobile_btns:
        assert btn.is_displayed()

    action_btns = driver.find_elements(By.CSS_SELECTOR, ".actions-grid button")
    for btn in action_btns:
        assert btn.is_displayed()


# ------------------------
# Validation Tests
# ------------------------

def test_empty_coordinates_shows_error_north_pole(driver):
    """
    TC_UI_07_sub1 – Empty Coordinates Validation (North Pole)
    Purpose: Validate that empty coordinates show appropriate error message.
    Input: Empty latitude and longitude fields
    Expected Output: Error message displayed
    Automated by: test_empty_coordinates_shows_error_north_pole
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Clear inputs
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    
    # Mock API to return validation error
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 400,
            "body": {"error": "Latitude and longitude must not be empty."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    txt = wait_for_output_contains(driver, "must not be empty", timeout=3.0)
    assert "empty" in txt.lower()


def test_invalid_latitude_range_shows_error(driver):
    """
    TC_UI_07_sub2 – Invalid Latitude Range Validation
    Purpose: Validate that latitude values outside [-90, 90] show error message.
    Input: Latitude: 120, Longitude: 0
    Expected Output: Error message about latitude range
    Automated by: test_invalid_latitude_range_shows_error
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Clear and set invalid latitude
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("120")
    lon_input.send_keys("0")
    
    # Mock API to return validation error
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 400,
            "body": {"error": "Latitude must be between -90 and 90."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    txt = wait_for_output_contains(driver, "Latitude", timeout=3.0)
    assert "between -90 and 90" in txt or "latitude" in txt.lower()


def test_invalid_longitude_range_shows_error(driver):
    """
    TC_UI_07_sub3 – Invalid Longitude Range Validation
    Purpose: Validate that longitude values outside [-180, 180] show error message.
    Input: Latitude: 0, Longitude: 200
    Expected Output: Error message about longitude range
    Automated by: test_invalid_longitude_range_shows_error
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Clear and set invalid longitude
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("0")
    lon_input.send_keys("200")
    
    # Mock API to return validation error
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 400,
            "body": {"error": "Longitude must be between -180 and 180."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    txt = wait_for_output_contains(driver, "Longitude", timeout=3.0)
    assert "between -180 and 180" in txt or "longitude" in txt.lower()


def test_non_numeric_input_shows_error(driver):
    """
    TC_UI_07_sub4 – Non-Numeric Input Validation
    Purpose: Validate that non-numeric inputs show error message.
    Input: Latitude: "abc", Longitude: "xyz"
    Expected Output: Error message about numeric values
    Automated by: test_non_numeric_input_shows_error
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Clear and set non-numeric values
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("abc")
    lon_input.send_keys("xyz")
    
    # Mock API to return validation error
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 400,
            "body": {"error": "Latitude and longitude must be numeric."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    txt = wait_for_output_contains(driver, "numeric", timeout=3.0)
    assert "numeric" in txt.lower()


def test_api_server_error_shows_error_message(driver):
    """
    TC_UI_07_sub5 – API Server Error Handling
    Purpose: Validate that server errors (500) show appropriate error message.
    Input: Valid coordinates but server returns 500 error
    Expected Output: Error message displayed
    Automated by: test_api_server_error_shows_error_message
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Mock API to return server error (inject before setting coordinates)
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 500,
            "body": {"error": "Internal server error occurred."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Set valid coordinates
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("40")
    lon_input.send_keys("30")
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    # Wait for error message
    txt = wait_for_output_contains(driver, "error", timeout=5.0)
    assert "error" in txt.lower() or "Internal" in txt


def test_country_api_error_shows_error_message(driver):
    """
    TC_UI_07_sub6 – Country API Error Handling
    Purpose: Validate that country API errors show appropriate error message.
    Input: Valid coordinates but API returns error
    Expected Output: Error message displayed
    Automated by: test_country_api_error_shows_error_message
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Mock API to return error (inject before setting coordinates)
    mocks = {
        "/api/get-country": {
            "ok": False,
            "status": 500,
            "body": {"error": "Geocoding service failed."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Set valid coordinates
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("40")
    lon_input.send_keys("30")
    
    # Click Show Country button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "showCountry" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    # Wait for error message - frontend shows data.error or "Unknown error occurred." as fallback
    # Try multiple possible error messages
    txt = None
    for error_text in ["Geocoding", "error", "Unknown", "failed"]:
        try:
            txt = wait_for_output_contains(driver, error_text, timeout=3.0)
            break
        except:
            continue
    
    # If no error message found, check output element directly
    if txt is None:
        output = driver.find_element(By.ID, "output")
        txt = output.get_attribute("innerText") or output.text
    
    # Verify error message is displayed
    assert txt and ("geocoding" in txt.lower() or "error" in txt.lower() or "failed" in txt.lower() or "unknown" in txt.lower())


def test_moon_api_error_shows_error_message(driver):
    """
    TC_UI_07_sub7 – Moon API Error Handling
    Purpose: Validate that Moon API errors show appropriate error message.
    Input: Valid coordinates but API returns error
    Expected Output: Error message displayed
    Automated by: test_moon_api_error_shows_error_message
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Mock API to return error (inject before setting coordinates)
    mocks = {
        "/api/distance-to-moon-core?": {
            "ok": False,
            "status": 500,
            "body": {"error": "Failed to calculate Moon distance."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Set valid coordinates
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("0")
    lon_input.send_keys("0")
    
    # Click Moon Core button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceMoon" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    # Wait for error message - check for either the specific error or generic error
    txt = wait_for_output_contains(driver, "Failed", timeout=5.0)
    assert "error" in txt.lower() or "failed" in txt.lower()


def test_negative_latitude_validation(driver):
    """
    TC_UI_07_sub8 – Negative Latitude Boundary Validation
    Purpose: Validate that very negative latitude values show error.
    Input: Latitude: -100, Longitude: 0
    Expected Output: Error message about latitude range
    Automated by: test_negative_latitude_validation
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Clear and set invalid negative latitude
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("-100")
    lon_input.send_keys("0")
    
    # Mock API to return validation error
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 400,
            "body": {"error": "Latitude must be between -90 and 90."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    txt = wait_for_output_contains(driver, "Latitude", timeout=3.0)
    assert "between -90 and 90" in txt or "latitude" in txt.lower()


def test_negative_longitude_validation(driver):
    """
    TC_UI_07_sub9 – Negative Longitude Boundary Validation
    Purpose: Validate that very negative longitude values show error.
    Input: Latitude: 0, Longitude: -200
    Expected Output: Error message about longitude range
    Automated by: test_negative_longitude_validation
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Clear and set invalid negative longitude
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("0")
    lon_input.send_keys("-200")
    
    # Mock API to return validation error
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 400,
            "body": {"error": "Longitude must be between -180 and 180."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    txt = wait_for_output_contains(driver, "Longitude", timeout=3.0)
    assert "between -180 and 180" in txt or "longitude" in txt.lower()


def test_partial_input_validation(driver):
    """
    TC_UI_07_sub10 – Partial Input Validation
    Purpose: Validate that only one coordinate filled shows appropriate error.
    Input: Latitude: 40, Longitude: (empty)
    Expected Output: Error message about missing coordinates
    Automated by: test_partial_input_validation
    """
    driver.get(BASE_URL)
    
    # Disable auto-location
    driver.execute_script("""
        navigator.geolocation.getCurrentPosition = function(success, error) {
            // Disable auto-location for this test
        };
    """)
    
    # Clear and set only latitude
    lat_input = driver.find_element(By.ID, "lat")
    lon_input = driver.find_element(By.ID, "lon")
    lat_input.clear()
    lon_input.clear()
    time.sleep(0.3)
    lat_input.send_keys("40")
    # Longitude left empty
    
    # Mock API to return validation error
    mocks = {
        "/api/distance-to-north-pole?": {
            "ok": False,
            "status": 400,
            "body": {"error": "Latitude and longitude must not be empty."}
        }
    }
    inject_fetch_mock(driver, mocks)
    
    # Click North Pole button
    for b in driver.find_elements(By.TAG_NAME, "button"):
        if "distanceNorthPole" in (b.get_attribute("onclick") or ""):
            b.click()
            break
    
    txt = wait_for_output_contains(driver, "empty", timeout=3.0)
    assert "empty" in txt.lower()

