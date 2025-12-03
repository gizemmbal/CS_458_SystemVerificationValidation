import ephem
import math
from datetime import datetime, timezone
from src.distance import distance_to_moon_core
from src.services.base_service import BaseService


class MoonService(BaseService):

    def moon_position_provider(self):
        moon = ephem.Moon()
        moon.compute(datetime.now(timezone.utc))

        return {
            "lat": math.degrees(moon.dec),   # Moon declination → Earth latitude
            "lon": math.degrees(moon.ra),    # Right ascension → usable longitude
            "core_radius_km": 1737
        }


    def get_distance_moon(self, lat, lon):
        self._validate_coordinates(lat, lon)

        try:
            dist = distance_to_moon_core(lat, lon, self.moon_position_provider)
            return {"distance": dist}
        except Exception:
            return {"error": "Failed to calculate Moon distance."}
