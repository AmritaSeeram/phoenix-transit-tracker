import pandas as pd

SEVERE_DELAY = 900
MODERATE_DELAY = 300


def classify_delay(delay_seconds: int) -> str:
    if delay_seconds >= SEVERE_DELAY:
        return "Severe"
    if delay_seconds >= MODERATE_DELAY:
        return "Moderate"
    return "Mild"


def process_feed(feed, bounds=None, route_whitelist=None):
    records = []

    for entity in feed.entity:
        if not entity.HasField("vehicle"):
            continue

        vehicle = entity.vehicle
        position = vehicle.position
        if position is None or position.latitude == 0 or position.longitude == 0:
            continue

        route_id = getattr(vehicle.trip, "route_id", "unknown") or "unknown"
        delay_seconds = int(vehicle.delay) if vehicle.HasField("delay") else 0

        if bounds is not None:
            if not (
                bounds["min_lat"] <= position.latitude <= bounds["max_lat"]
                and bounds["min_lon"] <= position.longitude <= bounds["max_lon"]
            ):
                continue

        if route_whitelist is not None and route_id not in route_whitelist:
            continue

        records.append(
            {
                "route": route_id,
                "latitude": position.latitude,
                "longitude": position.longitude,
                "delay_seconds": delay_seconds,
                "severity": classify_delay(delay_seconds),
            }
        )

    return pd.DataFrame(records)
