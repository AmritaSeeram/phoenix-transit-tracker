# Phoenix Transit Delay Tracker

A Streamlit dashboard for visualizing Valley Metro delays across North Phoenix, Downtown Phoenix, and Tempe.

## Setup

From `/home/amrit/projects/Project2`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the app

```bash
source .venv/bin/activate
streamlit run app.py
```

Open the browser at the URL shown by Streamlit, usually `http://localhost:8501`.

## Stop data

To generate Phoenix region stops from a GTFS `stops.txt` file:

```bash
python analyze_stops.py
```

This will create `data/stops_filtered.csv`.

## Notes

- If the live feed is unavailable, the dashboard displays offline sample data.
- The app includes route filtering and delay severity visualization.
