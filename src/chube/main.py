import sys

import requests


def search_stations(
    query: str, modes: None | list = None, max_results: int = 1
) -> list[dict]:
    params = {}
    if modes:
        params["modes"] = ",".join(modes)
    params["maxResults"] = max_results
    response = requests.get(
        f"https://api.tfl.gov.uk/StopPoint/Search/{query}", params=params
    )
    if "HUB" in response.json()["matches"][0]["id"]:
        children = get_station_data(response.json()["matches"][0]["id"])["children"]
        for child in children:
            if child["modes"] == ["tube"]:
                return child["id"], child["commonName"]
    return response.json()["matches"][0]["id"], response.json()["matches"][0]["name"]


def get_crowding(id: str) -> int:
    response = requests.get(f"https://api.tfl.gov.uk/crowding/{id}/Live")
    if response.ok:
        return int(response.json()["percentageOfBaseline"] * 100)
    else:
        return 0


def get_station_data(id: str) -> dict:
    response = requests.get(f"https://api.tfl.gov.uk/StopPoint/{id}")
    return response.json()


def get_arrivals(id: str) -> dict:
    response = requests.get(f"https://api.tfl.gov.uk/StopPoint/{id}/Arrivals")
    return response.json()


args = sys.argv[1:]

station_input = args[0]

station_match_id, station_match_name = search_stations(station_input, ["tube"])

while not station_match_id:
    print("No matching station found, try again.")
    station_input = input("Input desired chube station: ")
    station_match_id, station_match_name = search_stations(station_input, ["tube"])

crowd_capacity = get_crowding(station_match_id)
if crowd_capacity > 0:
    print(f"{station_match_name} is at {crowd_capacity}% crowd capacity.")

arrival_data = get_arrivals(station_match_id)

arrival_data.sort(key=lambda x: x["timeToStation"], reverse=False)
for a in arrival_data[:5]:
    lineName = a["lineName"]
    cardinal_bound = a["platformName"].split(" - ")[0]
    platform = a["platformName"].split(" - ")[1]
    destination = a["destinationName"].removesuffix(" Underground Station")
    timeToStation = int(a["timeToStation"] / 60)
    if timeToStation == 0:
        print(
            f"Due: {platform} ({cardinal_bound}) - {lineName} line service to {destination}"
        )
    else:
        print(
            f"{timeToStation} mins: {platform} ({cardinal_bound}) - {lineName} line service to {destination}"
        )
