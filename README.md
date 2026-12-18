# Smart Parking Management System — 10 Slots

## Features
- Attractive dashboard with total, available, occupied and occupancy metrics
- Visual status for all 10 parking slots
- Vehicle entry with slot assignment and basic validation
- Vehicle exit with confirmation
- SQLite database created automatically (`parking.db`)
- Parking records table and CSV download
- About page with project objectives, technologies and workflow

## Requirements
- Python 3.10 or newer (Python 3.13 supported)

## Run in VS Code on Windows
1. Extract this ZIP file.
2. Open the extracted `Smart_Parking_System` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Run these commands one by one:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

5. Open the local URL shown in the terminal (usually `http://localhost:8501`) in Chrome.

## Notes
- Keep the terminal open while using the app.
- Press `Ctrl + C` in the terminal to stop it.
- Parking data is stored in `parking.db` in the project folder. Do not delete it if you want to keep saved records.
- This academic demo uses manual entry/exit. It does not include physical sensors, camera-based number-plate recognition or online payments.
