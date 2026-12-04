import json
import os

import dotenv
import requests

dotenv.load_dotenv(".env")
TFL_KEY = os.getenv("TFL_KEY")

def search_stations(query: str, modes=None, max_results=1):
    params = {}
    if modes:
        params["modes"] = ",".join(modes)
    params["maxResults"] = max_results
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

station_input = input("Input desired chube station: ")
search = search_stations(station_input, ["tube"])
station_match_id, station_match_name = search["matches"][0]["id"], search["matches"][0]["name"]

# crowding = get_crowding("940GZZLUHWY", "piccadilly")
# station_data = get_station_data("940GZZLUHWY")
arrival_data = get_arrivals(station_match_id)
arrival_data.sort(key=lambda x: x['timeToStation'], reverse=False)
for a in arrival_data:
    lineName = a["lineName"]
    cardinal_bound = a["platformName"].split(" - ")[0]
    platform = a["platformName"].split(" - ")[1]
    destination = a["destinationName"].removesuffix("Underground Station")
    timeToStation = a["timeToStation"]
    print(f"{platform} for the {cardinal_bound} {lineName} line service to {destination}")
    print(f"The train will arrive in {int(timeToStation / 60)} minutes")
# print(json.dumps(arrival_data, indent=4))
