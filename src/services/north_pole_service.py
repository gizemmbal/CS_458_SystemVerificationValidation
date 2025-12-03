from src.distance import distance_to_north_pole
from src.services.base_service import BaseService


class NorthPoleService(BaseService):

    # -------------------------------
    # Distance Calculation
    # -------------------------------
    def get_distance_north_pole(self, lat, lon):
        self._validate_coordinates(lat, lon)

        try:
            dist = distance_to_north_pole(lat, lon)
        except Exception:
            return {"error": "Failed to calculate distance to North Pole."}

        return {"distance": dist}


