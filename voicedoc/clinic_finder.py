"""
Module for finding nearest clinics using OpenStreetMap Overpass API.
"""
import requests

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def find_nearest_clinics(lat: float, lng: float) -> str:
    """
    Queries Overpass API for hospitals and clinics within 10km.
    Returns a formatted string in Urdu with up to 3 results.
    """
    try:
        query = f"""
        [out:json];
        (
          node["amenity"="hospital"](around:10000,{lat},{lng});
          node["amenity"="clinic"](around:10000,{lat},{lng});
          node["amenity"="health_post"](around:10000,{lat},{lng});
        );
        out body 3;
        """

        response = requests.post(OVERPASS_URL, data={'data': query}, timeout=15)
        response.raise_for_status()

        data = response.json()
        elements = data.get('elements', [])

        if not elements:
            return "Aapke ilaaqe mein koi clinic nahi mila. Apne nazdeek ke sarkari hospital jaayein."

        results = []
        for i, element in enumerate(elements[:3], 1):
            tags = element.get('tags', {})
            name = tags.get('name', 'Namaan Clinic / Hospital')

            # Try to build address
            addr_parts = []
            if 'addr:street' in tags: addr_parts.append(tags['addr:street'])
            if 'addr:city' in tags: addr_parts.append(tags['addr:city'])

            address = ", ".join(addr_parts) if addr_parts else "Pata na-maloom"

            results.append(f"{i}. {name} - {address}")

        clinic_list_str = "\n".join(results)
        return f"Aapke nazdeek ke clinics:\n{clinic_list_str}"

    except requests.exceptions.RequestException as e:
        print(f"Error calling Overpass API: {e}")
        return "System mein kharabi ki wajah se clinics nahi mil sake. Baraye meharbani kisi qareebi aspatal jayein."
    except Exception as e:
        print(f"Error finding clinics: {e}")
        return "System mein kharabi ki wajah se clinics nahi mil sake."

def get_clinic_message(location_string: str = None, lat: float = None, lng: float = None) -> str:
    """
    Parses location and calls find_nearest_clinics.
    Accepts explicit lat/lng or attempts to parse a string (fallback).
    """
    if lat is not None and lng is not None:
        return find_nearest_clinics(lat, lng)

    # If string parsing is needed (e.g., WhatsApp sends them as text in some formats)
    # However, Twilio usually sends Latitude and Longitude as separate form fields
    # We will assume caller extracted lat/lng directly and passed them.
    if location_string:
        try:
            # basic naive parse if comma separated
            parts = location_string.split(',')
            if len(parts) == 2:
                lat = float(parts[0].strip())
                lng = float(parts[1].strip())
                return find_nearest_clinics(lat, lng)
        except ValueError:
            pass

    return "Baraye meharbani apni location theek se share karein."
