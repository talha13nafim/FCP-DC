# stations.py

import requests
import re
from functools import lru_cache

def normalize_name(name):
    """Normalize station names for consistent lookup."""
    return re.sub(r'[^a-z0-9]', '', name.lower())

def fetch_stations():
    """Fetch the latest station list from FFWC API."""
    url = "https://api.ffwc.gov.bd/data_load/stations/?format=json"
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.json()

@lru_cache(maxsize=1)
def get_station_list():
    """Return the station list without blocking app startup at import time."""
    return fetch_stations()

def get_station_name_lookup(station_list):
    return {
        normalize_name(station["name"]): station["name"]
        for station in station_list
    }

def get_station_name_by_id(station_id):
    """Get station name by ID from the fetched station list."""
    for station in get_station_list():
        if station["id"] == station_id:
            return station["name"]
    return f"Unknown ID {station_id}"

# Define categories (regions)
BASE_CATEGORIES = {
    "Sylhet Region": [
        "Bhairabbazar", "Habiganj", "Manu-RB", "Moulvibazar", "Sherpur-Sylhet", "Mymensingh", "Sylhet",
        "Amalshid", "Sheola", "Jamalpur", "Jariajanjail", "Kanaighat", "Sunamganj", "Bahadurabad",
        "Durgapur", "Sarighat", "Nakuagaon", "Lourergorh", "Kalmakanda", "Dewanganj", "Netrokona",
        "Khaliajuri", "Jaflong", "Derai", "Zakiganj", "Markuli"
    ],
    "Rajshahi Region": [
        "Rajshahi", "Serajganj", "Atrai", "C-Nawabganj", "Mohadevpur", "Bogra", "Chakrahimpur",
        "Naogaon", "Rohanpur", "Gaibandha", "Chilmari", "Fulchari", "Nilphamari", "Kaunia",
        "Kurigram", "Panchagarh", "Thakurgaon", "Dinajpur"
    ],
    "Dhaka Region": [
        "Madaripur", "Sureshswar", "Bhagyakul", "Faridpur", "Hariharpara", "Narayanganj", "Dhaka",
        "Demra", "Goalondo", "Mirpur", "Taraghat", "Aricha", "Jagir", "Tongi", "Nayarhat"
    ],
    "Khulna Region": [
        "Mongla", "Shakra", "Khulna", "Kalaroa", "Jhikargacha", "Kamarkhali", "Chuadanga",
        "Hatboalia", "Gorai-RB", "Hardinge-RB", "Bagerhat", "Morelganj", "Satkhira", "Kaliganj",
        "Assasuni", "Shyamnagar", "Debhata", "Tala", "Dumuria", "Paikgachha", "Koyra", "Dacope"
    ],
    "Barishal Region": [
        "Daulatkhan", "Bhola", "Manpura", "Barisal", "Patuakhali", "Kalapara", "Barguna",
        "Jhalokathi", "Rajapur", "Kuakata", "Mathbaria", "Amtali"
    ],
    "Chattogram Region": [
        "Chiringa", "Lama", "Dohazari", "Bandarban", "Panchpukuria", "Narayanhat", "Ramgarh",
        "Chandpur", "Parshuram", "Comilla", "Jibanpur", "Hatia", "Chittagong"
    ]
}

@lru_cache(maxsize=1)
def get_categories():
    """Return categories filtered to stations currently present in the API."""
    try:
        station_name_lookup = get_station_name_lookup(get_station_list())
    except requests.RequestException:
        return {category: list(stations) for category, stations in BASE_CATEGORIES.items()}

    categories = {}
    for category, stations in BASE_CATEGORIES.items():
        categories[category] = [
            station_name_lookup[normalize_name(station)]
            for station in stations if normalize_name(station) in station_name_lookup
        ]
    return categories

if __name__ == "__main__":
    print("Sylhet Region stations:", get_categories()["Sylhet Region"])
