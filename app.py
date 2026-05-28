from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from fetch_feed import fetch_gtfs_data
from process_delays import process_feed

ROOT = Path(__file__).resolve().parent
STOPS_PATH = ROOT / "data" / "stops_filtered.csv"

SAMPLE_STOPS = [
    {"stop_name": "Downtown Phoenix Transit Center", "stop_lat": 33.4505, "stop_lon": -112.0728},
    {"stop_name": "Central Ave & Campbell Ave", "stop_lat": 33.4858, "stop_lon": -112.0565},
    {"stop_name": "Tempe Transit Center", "stop_lat": 33.4255, "stop_lon": -111.9400},
]

SAMPLE_VEHICLES = [
    {"route": "Line 51", "latitude": 33.4850, "longitude": -112.0560, "delay_seconds": 120, "severity": "Moderate"},
    {"route": "Line 70", "latitude": 33.4520, "longitude": -112.0700, "delay_seconds": 45, "severity": "Mild"},
    {"route": "Line 72", "latitude": 33.4240, "longitude": -111.9390, "delay_seconds": 305, "severity": "Moderate"},
    {"route": "Line 90", "latitude": 33.4490, "longitude": -112.0650, "delay_seconds": 920, "severity": "Severe"},
]


def load_stops():
    if STOPS_PATH.exists():
        try:
            stops = pd.read_csv(STOPS_PATH, dtype={"stop_name": str, "stop_lat": float, "stop_lon": float})
            if not stops.empty:
                return stops
        except Exception:
            pass
    return pd.DataFrame(SAMPLE_STOPS)


def sample_data():
    return pd.DataFrame(SAMPLE_VEHICLES)


def main():
    st.set_page_config(page_title="Phoenix Transit Delay Tracker", layout="wide")
    st.title("Phoenix Transit Delay Tracker")
    st.markdown(
        """
        Real-time Valley Metro delay tracking for North Phoenix, Downtown Phoenix, and Tempe.
        If the live GTFS-Realtime feed is unavailable, the app shows sample transit data.
        """
    )

    stops = load_stops()
    min_lat = stops["stop_lat"].min()
    max_lat = stops["stop_lat"].max()
    min_lon = stops["stop_lon"].min()
    max_lon = stops["stop_lon"].max()
    region_bounds = {
        "min_lat": min_lat - 0.02,
        "max_lat": max_lat + 0.02,
        "min_lon": min_lon - 0.02,
        "max_lon": max_lon + 0.02,
    }

    st.sidebar.header("Phoenix region settings")
    st.sidebar.write("Loaded filtered stop data for North Phoenix, Downtown Phoenix, and Tempe.")
    st.sidebar.write(f"Stops: {len(stops)}")

    feed = fetch_gtfs_data()
    if feed is None:
        st.warning("Live GTFS-Realtime feed unavailable. Showing offline sample data.")
        df = sample_data()
    else:
        df = process_feed(feed, bounds=region_bounds)
        if df.empty:
            st.warning("No live vehicles found in the target Phoenix region. Showing sample data.")
            df = sample_data()

    if df.empty:
        st.error("Unable to display transit data.")
        return

    routes = sorted(df["route"].dropna().unique())
    selected_routes = st.sidebar.multiselect("Filter routes", routes, default=routes)
    if selected_routes:
        df = df[df["route"].isin(selected_routes)]

    st.subheader("Live delay summary")
    st.write(f"Active vehicles: {len(df)}")
    st.dataframe(df.sort_values(by="delay_seconds", ascending=False).reset_index(drop=True))

    fig = px.scatter_mapbox(
        df,
        lat="latitude",
        lon="longitude",
        color="severity",
        hover_name="route",
        hover_data={"delay_seconds": True, "severity": True},
        zoom=11,
        height=600,
        color_discrete_map={"Mild": "green", "Moderate": "orange", "Severe": "red"},
    )
    fig.update_layout(mapbox_style="open-street-map", margin={"l": 0, "r": 0, "t": 0, "b": 0})
    st.plotly_chart(fig, use_container_width=True)

    if not stops.empty:
        st.subheader("Filtered Phoenix stops")
        st.dataframe(stops)

    st.subheader("Delay severity breakdown")
    stats = df["severity"].value_counts().reindex(["Severe", "Moderate", "Mild"]).fillna(0)
    st.bar_chart(stats)


if __name__ == "__main__":
    main()
