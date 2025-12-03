import math

def distance_on_sphere(lat1, lon1, lat2, lon2, radius_km=6371):
    """
    Calculate the great-circle distance between two points on a sphere using the Haversine formula.
    
    Args:
        lat1, lon1: Latitude and longitude of first point in degrees
        lat2, lon2: Latitude and longitude of second point in degrees
        radius_km: Radius of the sphere in kilometers (default: Earth's radius)
    
    Returns:
        Distance in kilometers
    """
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = math.sin(dlat / 2) ** 2 + \
        math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = radius_km * c
    return distance



def distance_to_north_pole(lat, lon):
    """
    Calculate the distance from a given point to the North Pole.
    
    Args:
        lat: Latitude in degrees
        lon: Longitude in degrees
    
    Returns:
        Distance to North Pole in kilometers
    """
    NORTH_POLE_LAT = 90
    NORTH_POLE_LON = 0

    return distance_on_sphere(lat, lon, NORTH_POLE_LAT, NORTH_POLE_LON)


def distance_to_moon_core(lat, lon, moon_position_provider):
    """
    Calculate the distance from a user's location to the Moon's core.
    
    Args:
        lat: User's latitude in degrees
        lon: User's longitude in degrees
        moon_position_provider: Callable that returns current Moon position as dict
            with keys: "lat", "lon", "core_radius_km"
    
    Returns:
        Distance to Moon's core in kilometers
    """

    moon = moon_position_provider()
    moon_lat = moon["lat"]
    moon_lon = moon["lon"]
    moon_core_radius = moon["core_radius_km"]

    # Distance from Earth surface to Moon surface
    surface_distance = distance_on_sphere(lat, lon, moon_lat, moon_lon)

    # Total distance to Moon core = surface distance + core radius
    total_distance = surface_distance + moon_core_radius

    return total_distance
