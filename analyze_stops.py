import pandas as pd
from pathlib import Path

STOPS_FILE = Path("stops.txt")
OUTPUT_FILE = Path("data/stops_filtered.csv")

KEYWORDS = [
    "North Phoenix",
    "Downtown",
    "Tempe",
    "Central Ave",
    "Mill Ave",
    "University Dr",
    "Camelback",
    "Bell Rd",
    "Roosevelt",
    "Grant St",
    "Washington St",
]


def filter_stops():
    if not STOPS_FILE.exists():
        raise FileNotFoundError(
            f"{STOPS_FILE} not found. Place a GTFS stops.txt file in the project root."
        )

    stops = pd.read_csv(STOPS_FILE, dtype=str)
    required_columns = {"stop_name", "stop_lat", "stop_lon"}
    missing = required_columns.difference(stops.columns)
    if missing:
        raise ValueError(f"stops.txt must include columns: {', '.join(sorted(missing))}")

    pattern = "|".join(KEYWORDS)
    filtered = stops[stops["stop_name"].str.contains(pattern, case=False, na=False)].copy()

    if filtered.empty:
        print("No stops matched the Phoenix region keywords. Update KEYWORDS or use a different GTFS stops file.")
        return

    filtered["stop_lat"] = filtered["stop_lat"].astype(float)
    filtered["stop_lon"] = filtered["stop_lon"].astype(float)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    filtered.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved {len(filtered)} filtered stops to {OUTPUT_FILE}")


if __name__ == "__main__":
    filter_stops()
