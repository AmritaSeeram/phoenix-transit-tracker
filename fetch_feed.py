import requests
from google.transit import gtfs_realtime_pb2

GTFS_URL = "https://api.valleymetro.org/gtfsrt/vehiclepositions"
TIMEOUT_SECONDS = 15


def fetch_gtfs_data():
    try:
        response = requests.get(GTFS_URL, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        feed = gtfs_realtime_pb2.FeedMessage()
        feed.ParseFromString(response.content)
        return feed
    except Exception as exc:
        print(f"Unable to fetch GTFS-Realtime feed: {exc}")
        return None
