import os

import dotenv
import requests

dotenv.load_dotenv(".env")
TFL_KEY = os.getenv("TFL_KEY")

def search_stations(query: str, modes=None, max_results=1) -> list[dict]:
    params = {}
    if modes:
        params["modes"] = ",".join(modes)
    params["maxResults"] = max_results
    response = requests.get(
        f"https://api.tfl.gov.uk/StopPoint/Search/{query}",
        params=params,
    )
    if len(response.json()["matches"]) < 1:
        print("No matching station found")
    else:
        return response.json()["matches"]

def get_crowding(id: str) -> int:
    response = requests.get(f"https://api.tfl.gov.uk/crowding/{id}/Live")
    return int(response.json()["percentageOfBaseline"] * 100)

def get_station_data(id: str) -> str:
    response = requests.get(f"https://api.tfl.gov.uk/StopPoint/{id}")
    return response.json()

def get_arrivals(id: str) -> str:
    response = requests.get(f"https://api.tfl.gov.uk/StopPoint/{id}/Arrivals")
    return response.json()

station_input = input("Input desired chube station: ")
matches = search_stations(station_input, ["tube"])
while len(matches) < 1:
    print("No matching station found, try again.")
    station_input = input("Input desired chube station: ")
    matches = search_stations(station_input, ["tube"])

station_match_id, station_match_name = matches[0]["id"], matches[0]["name"]

crowd_capacity = get_crowding(station_match_id)
print(f"{station_match_name} is at {crowd_capacity}% crowd capacity.")

arrival_data = get_arrivals(station_match_id)
arrival_data.sort(key=lambda x: x['timeToStation'], reverse=False)
for a in arrival_data[:5]:
    lineName = a["lineName"]
    cardinal_bound = a["platformName"].split(" - ")[0]
    platform = a["platformName"].split(" - ")[1]
    destination = a["destinationName"].removesuffix("Underground Station")
    timeToStation = a["timeToStation"]
    print(f"{platform} for the {cardinal_bound} {lineName} line service to {destination}")
    print(f"The train will arrive in {int(timeToStation / 60)} minutes")
