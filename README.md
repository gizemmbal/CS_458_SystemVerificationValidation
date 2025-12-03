# CS458 Geographic Calculator

This project was developed as part of the CS458 – Software Verification and Validation course. The application processes geographic calculations based on user coordinates.

## Features

- Detects the country using Google Geocoding API
- Calculates distance to the North Pole
- Calculates distance to the Moon’s core using real-time Moon position
- Displays location on a map with an auto-placed marker

The project was built fully using Test Driven Development (TDD). Automated tests cover backend and frontend using pytest and Selenium.

## Required Software

- Python 3.10+
- pip
- Google Chrome (required for Selenium UI tests)
- Google Geocoding API key
- Optional but recommended: venv or virtualenv

## Installation & Setup
Create and activate a virtual environment:

Windows:
python -m venv venv
venv\Scripts\activate

macOS:
python3 -m venv venv
source venv/bin/activate

Install dependencies:

pip install --upgrade pip
pip install -r requirements.txt

## Google API Key Configuration

Enable Geocoding API in Google Cloud Console, then create:

src/config.txt

Add:

GOOGLE_API_KEY=<YOUR_API_KEY>

## Running the Application

python run.py --local

Open in browser:

http://127.0.0.1:5001/

## API Endpoints

- /api/get-country
- /api/distance-to-north-pole
- /api/distance-to-moon-core

## Running Tests

pytest

ChromeDriver is downloaded automatically via webdriver-manager. Tests will fail if Google Chrome is not installed.

## Folder Structure

src/
  app.py
  distance.py
  moon.py
  services/
    geo_service.py
    north_pole_service.py
    moon_core_service.py
templates/
  index.html
static/
  app.js
  styles.css
tests/
  test_*.py
run.py
