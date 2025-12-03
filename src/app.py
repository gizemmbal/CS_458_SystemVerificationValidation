from flask import Flask, request, jsonify, render_template

from src.services.geo_service import GeoService
from src.services.north_pole_service import NorthPoleService
from src.services.moon_service import MoonService
from src.config import Config

Config.load()

def create_app():
    app = Flask(__name__)

    @app.route("/")
    def index():
        return render_template("index.html", google_api_key=Config.GOOGLE_API_KEY)


    # -------------------------------
    # Distance to North Pole
    # -------------------------------
    @app.route("/api/distance-to-north-pole")
    def api_distance_to_north_pole():
        lat = request.args.get("lat", type=float)
        lon = request.args.get("lon", type=float)

        north_pole_service = NorthPoleService()
        try:
            result = north_pole_service.get_distance_north_pole(lat, lon)
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 400
        except RuntimeError as re:
            return jsonify({"error": str(re)}), 500


        return jsonify({"distance_km": result["distance"]})

    # -------------------------------
    # Distance to Moon Core
    # -------------------------------
    @app.route("/api/distance-to-moon-core")
    def api_distance_to_moon_core():
        lat = request.args.get("lat", type=float)
        lon = request.args.get("lon", type=float)


        moon_service = MoonService()
        try:
            result = moon_service.get_distance_moon(lat, lon)
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 400
        except RuntimeError as re:
            return jsonify({"error": str(re)}), 500

        return jsonify({"distance_km": result["distance"]})

    # -------------------------------
    # Reverse Geocoding (Country)
    # -------------------------------
    @app.route("/api/get-country")
    def api_get_country():
        lat = request.args.get("lat", type=float)
        lon = request.args.get("lon", type=float)

        service = GeoService()
        try:
            result = service.get_country_from_coordinates(lat, lon)
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 400
        except RuntimeError as re:
            return jsonify({"error": str(re)}), 500

        return jsonify(result)

    return app
