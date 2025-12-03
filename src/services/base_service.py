"""
Base Service Class

Provides common validation functionality for all service classes.
"""


class BaseService:
    """
    Base class for all service classes with common validation methods.
    """
    
    def _validate_coordinates(self, lat, lon):
        """
        Validate latitude and longitude coordinates.
        
        Args:
            lat: Latitude in degrees
            lon: Longitude in degrees
            
        Raises:
            ValueError: If coordinates are invalid
        """
        if lat is None or lon is None:
            raise ValueError("Latitude and longitude must not be empty.")

        if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
            raise ValueError("Latitude and longitude must be numeric.")

        if not (-90 <= lat <= 90):
            raise ValueError("Latitude must be between -90 and 90.")

        if not (-180 <= lon <= 180):
            raise ValueError("Longitude must be between -180 and 180.")

