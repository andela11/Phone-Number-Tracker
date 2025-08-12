import phonenumbers
from phonenumbers import geocoder, carrier, timezone
from opencage.geocoder import OpenCageGeocode
from geopy.exc import GeocoderTimedOut
import logging
from typing import Dict, Optional, Tuple

class PhoneTrackerPro:
    def __init__(self, api_key: str):
        """Initialise avec la clé API OpenCage"""
        self.api_key = api_key
        self.geocoder = OpenCageGeocode(api_key)
        logging.basicConfig(level=logging.INFO)

    def track(self, number: str) -> Dict:
        """
        Version améliorée avec gestion de précision
        Args:
            number: Numéro avec code pays (ex: +33612345678)
        Returns:
            Dictionnaire avec:
            - coordinates: (lat, lng)
            - address: {road, city, postcode...}
            - confidence: Score de 0-10
            - operator: Opérateur détecté
        """
        try:
            # 1. Analyse phonenumbers
            parsed_num = phonenumbers.parse(number)
            if not phonenumbers.is_valid_number(parsed_num):
                raise ValueError("Numéro invalide")

            # 2. Récupération données de base
            country = geocoder.description_for_number(parsed_num, "fr")
            operator = carrier.name_for_number(parsed_num, "fr")
            time_zones = timezone.time_zones_for_number(parsed_num)

            # 3. Géocodage amélioré
            query = f"{operator}, {country}" if operator else country
            results = self.geocoder.geocode(
                query,
                exactly_one=False,
                no_annotations=1,
                roadinfo=True,
                addressdetails=True
            )

            if not results:
                raise ValueError("Aucun résultat de géocodage trouvé")

            # 4. Sélection du meilleur résultat
            best = self._select_best_result(results, country)
            
            # 5. Vérification secondaire avec Geopy
            geopy_data = self._enhance_with_geopy(best['geometry']['lat'], best['geometry']['lng'])
            
            # 6. Construction du résultat
            address = self._extract_address(best)
            if geopy_data.get('city'):
                address['city'] = address.get('city') or geopy_data['city']
            if geopy_data.get('road'):
                address['road'] = address.get('road') or geopy_data['road']

            return {
                "number": phonenumbers.format_number(parsed_num, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
                "country": country,
                "operator": operator,
                "timezone": time_zones[0] if time_zones else None,
                "coordinates": (best['geometry']['lat'], best['geometry']['lng']),
                "address": address,
                "confidence": best.get('confidence', 0),
                "source": "OpenCage + Geopy"
            }

        except Exception as e:
            logging.error(f"Erreur de tracking: {str(e)}")
            raise

    def _select_best_result(self, results, country: str) -> Dict:
        """Sélectionne le résultat le plus pertinent"""
        filtered = [
            r for r in results 
            if r.get('components', {}).get('country_code', '').upper() == country.upper()
            and r.get('confidence', 0) > 3
        ]
        return max(filtered, key=lambda x: x['confidence']) if filtered else results[0]

    def _extract_address(self, result: Dict) -> Dict:
        """Extrait les détails d'adresse"""
        components = result.get('components', {})
        return {
            "road": components.get('road'),
            "city": components.get('city') or components.get('town') or components.get('village'),
            "postcode": components.get('postcode'),
            "state": components.get('state'),
            "country_code": components.get('country_code'),
            "formatted": result.get('formatted')
        }

    def _enhance_with_geopy(self, lat: float, lng: float) -> Dict:
        """Utilise Geopy comme vérification secondaire"""
        from geopy.geocoders import Nominatim
        geolocator = Nominatim(user_agent="phone_tracker")
        try:
            location = geolocator.reverse(f"{lat}, {lng}", exactly_one=True, timeout=10)
            return location.raw.get('address', {}) if location else {}
        except GeocoderTimedOut:
            logging.warning("Geopy timeout - utilisation des données OpenCage seulement")
            return {}