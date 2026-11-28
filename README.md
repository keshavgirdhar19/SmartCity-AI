# SmartCity AI
**Making Cities Smarter, One Report at a Time.**

A student-built civic issue reporting and tracking prototype for the TuteDude Buildathon.

## Features
- Submit civic issue reports with category, description, area and optional photo.
- Generate a unique complaint ID.
- Track complaint status.
- Admin dashboard with issue/status charts.
- Update status and export reports as CSV.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Create/activate a virtual environment (optional).
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `streamlit run app.py`

## Important prototype disclosure
This is an independent student prototype, not an official government service. It does not connect to municipal authorities. The image-assistance message is a filename-keyword demo placeholder, not a trained computer-vision model. Reports are stored in a local SQLite database (`smartcity.db`).

## Tech stack
Python, Streamlit, SQLite, Pandas, Plotly, Pillow.
