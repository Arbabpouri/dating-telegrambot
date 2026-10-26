from geopy import distance
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from functools import lru_cache


# user_agent رو یکتا کن (اسم پروژه + یه عدد/ایمیل خودت)
geolocator = Nominatim(user_agent="iran_location_app_arbabpouri_7391", timeout=10)
geocode = RateLimiter(
    geolocator.geocode,
    min_delay_seconds=1.1,
    max_retries=5,
    error_wait_seconds=5,
    swallow_exceptions=True,
)


# name to gps
@lru_cache(maxsize=None)
def get_coordinates(city_name) -> tuple:
    # return (x, y) or (0, 0)
    try:
        query = f"{city_name}, Iran"
        location = geocode(query, exactly_one=True, language="fa", country_codes="ir")
        if location:
            return location.longitude, location.latitude
        return (0, 0)
    except Exception as e:
        print(e)
        return (0, 0)


# gps to name
def get_city_province(x, y) -> tuple:
    
    location = geolocator.reverse((y, x), language="fa")
    
    if location and "address" in location.raw:

        address = location.raw["address"]

        city = address.get('county', None) or address.get("city", None) or address.get("town", None) or address.get("village", None)
        city = city if city else None

        province = address.get("province", None) or address.get("state", None)

        return province, city
    
    return None, None


# distance between origin and destination gps
def get_distance(origin, destination) -> float:
    return distance.geodesic(origin, destination).km
