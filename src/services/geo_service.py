from typing import Optional
import requests
from src.config import Config
from src.services.base_service import BaseService


class GeoService(BaseService):

    COUNTRY_MAP = {
        "TR": "Turkey",
        "US": "United States",
        "CA": "Canada",
        "MX": "Mexico",
        "BR": "Brazil",
        "AR": "Argentina",
        "CL": "Chile",
        "CO": "Colombia",
        "GB": "United Kingdom",
        "IE": "Ireland",
        "DE": "Germany",
        "FR": "France",
        "IT": "Italy",
        "ES": "Spain",
        "PT": "Portugal",
        "NL": "Netherlands",
        "BE": "Belgium",
        "LU": "Luxembourg",
        "CH": "Switzerland",
        "AT": "Austria",
        "DK": "Denmark",
        "SE": "Sweden",
        "NO": "Norway",
        "FI": "Finland",
        "PL": "Poland",
        "CZ": "Czech Republic",
        "SK": "Slovakia",
        "HU": "Hungary",
        "RO": "Romania",
        "BG": "Bulgaria",
        "GR": "Greece",
        "RU": "Russia",
        "UA": "Ukraine",
        "BY": "Belarus",
        "CN": "China",
        "JP": "Japan",
        "KR": "South Korea",
        "IN": "India",
        "PK": "Pakistan",
        "BD": "Bangladesh",
        "ID": "Indonesia",
        "PH": "Philippines",
        "MY": "Malaysia",
        "SG": "Singapore",
        "TH": "Thailand",
        "VN": "Vietnam",
        "AU": "Australia",
        "NZ": "New Zealand",
        "SA": "Saudi Arabia",
        "AE": "United Arab Emirates",
        "QA": "Qatar",
        "KW": "Kuwait",
        "OM": "Oman",
        "BH": "Bahrain",
        "IL": "Israel",
        "JO": "Jordan",
        "LB": "Lebanon",
        "EG": "Egypt",
        "MA": "Morocco",
        "TN": "Tunisia",
        "DZ": "Algeria",
        "ZA": "South Africa",
    }
    LOCAL_TO_ENG = {
        "Türkiye": "Turkey",
        "Amerika Birleşik Devletleri": "United States",
        "Kanada": "Canada",
        "Meksika": "Mexico",
        "Brezilya": "Brazil",
        "Arjantin": "Argentina",
        "Şili": "Chile",
        "Kolombiya": "Colombia",
        "Birleşik Krallık": "United Kingdom",
        "İrlanda": "Ireland",
        "Almanya": "Germany",
        "Fransa": "France",
        "İtalya": "Italy",
        "İspanya": "Spain",
        "Portekiz": "Portugal",
        "Hollanda": "Netherlands",
        "Belçika": "Belgium",
        "Lüksemburg": "Luxembourg",
        "İsviçre": "Switzerland",
        "Avusturya": "Austria",
        "Danimarka": "Denmark",
        "İsveç": "Sweden",
        "Norveç": "Norway",
        "Finlandiya": "Finland",
        "Polonya": "Poland",
        "Çekya": "Czech Republic",
        "Slovakya": "Slovakia",
        "Macaristan": "Hungary",
        "Romanya": "Romania",
        "Bulgaristan": "Bulgaria",
        "Yunanistan": "Greece",
        "Rusya": "Russia",
        "Ukrayna": "Ukraine",
        "Beyaz Rusya": "Belarus",
        "Çin": "China",
        "Japonya": "Japan",
        "Güney Kore": "South Korea",
        "Hindistan": "India",
        "Pakistan": "Pakistan",
        "Bangladeş": "Bangladesh",
        "Endonezya": "Indonesia",
        "Filipinler": "Philippines",
        "Malezya": "Malaysia",
        "Singapur": "Singapore",
        "Tayland": "Thailand",
        "Vietnam": "Vietnam",
        "Avustralya": "Australia",
        "Yeni Zelanda": "New Zealand",
        "Suudi Arabistan": "Saudi Arabia",
        "Birleşik Arap Emirlikleri": "United Arab Emirates",
        "Katar": "Qatar",
        "Kuveyt": "Kuwait",
        "Umman": "Oman",
        "Bahreyn": "Bahrain",
        "İsrail": "Israel",
        "Ürdün": "Jordan",
        "Lübnan": "Lebanon",
        "Mısır": "Egypt",
        "Fas": "Morocco",
        "Tunus": "Tunisia",
        "Cezayir": "Algeria",
        "Güney Afrika": "South Africa",
    }

    def _fetch_google_country(self, lat: float, lon: float) -> Optional[str]:
        url = (
            "https://maps.googleapis.com/maps/api/geocode/json"
            f"?latlng={lat},{lon}&language=en&key={Config.GOOGLE_API_KEY}"
        )

        try:
            response = requests.get(url, timeout=5)
            data = response.json()
        except Exception as exc:
            raise RuntimeError("Geocoding service failed.") from exc

        if data.get("status") != "OK":
            return "NO_COUNTRY"

        try:
            results = data["results"]
            if not results:
                return "NO_COUNTRY"

            for result in results:
                if "country" in result.get("types", []):
                    comp = result["address_components"]
                    # Find the country component (not just use comp[0])
                    for component in comp:
                        if "country" in component.get("types", []):
                            iso = component.get("short_name", "")
                            long_name = component.get("long_name", "")
                            if iso in self.COUNTRY_MAP:
                                return self.COUNTRY_MAP[iso]
                            return long_name
            return "NO_COUNTRY"
        except Exception:
            return "NO_COUNTRY"


    def get_country_from_coordinates(self, lat, lon):
        self._validate_coordinates(lat, lon)

        try:
            country = self._fetch_google_country(lat, lon)
        except Exception:
            raise RuntimeError("Geocoding service failed.")

        if country is None or country == "NO_COUNTRY":
            return {"error": "No country found for the given coordinates."}

        normalized = self.LOCAL_TO_ENG.get(country, country)
        return {"country": normalized}

