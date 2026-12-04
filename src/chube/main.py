import json
import os

import dotenv
import requests

dotenv.load_dotenv(".env")
TFL_KEY = os.getenv("TFL_KEY")

def search_stations(query: str, modes=None):
    params = {}
    if modes:
        params["modes"] = ",".join(modes)
    response = requests.get(
        f"https://api.tfl.gov.uk/StopPoint/Search/{query}",
        params=params,
    )
    return response.json()

def get_crowding(id, line, direction="all"):
    response = requests.get(f"https://api.tfl.gov.uk/StopPoint/{id}/Crowding/{line}?direction={direction}")
    return response.json()

def get_station_data(id: str) -> str:
    response = requests.get(f"https://api.tfl.gov.uk/StopPoint/{id}")
    return response.json()

def get_arrivals(id: str) -> str:
    response = requests.get(f"https://api.tfl.gov.uk/StopPoint/{id}/Arrivals")
    return response.json()


# search = search_stations("holloway road", ["tube"])
# crowding = get_crowding("940GZZLUHWY", "piccadilly")
# station_data = get_station_data("940GZZLUHWY")
arrival_data = get_arrivals("940GZZLUHWY")
print(json.dumps(arrival_data, indent=4))
