PONRAJ .P — 2027 LIFE TRACKER

HOW TO RUN ON WINDOWS
1. Extract the ZIP folder.
2. Install Python 3.10 or newer if it is not already installed.
3. Double-click run_windows.bat.
4. Wait for Flask to start, then open http://127.0.0.1:5000 in Chrome.
5. Keep the black terminal window open while using the website.

FEATURES
- Neon galaxy-inspired dashboard based on the supplied reference, using one continuous full-page galaxy background.
- Daily attendance: Present, Absent, Exam, Leave.
- Change a day's status whenever needed; updates save immediately.
- 2027 calendar and daily notes.
- Weekly savings entries restricted to Saturdays, with a Saturday–Friday weekly total and a configurable ₹ savings goal.
- Attendance and savings analysis.
- Daily history and search.
- Settings for display name, goal and quote.
- JSON backup export.

DATA STORAGE
All entries are stored in life_tracker.db in this folder using SQLite. Refreshing the page or closing the browser does not remove records. Do not delete life_tracker.db if you want to keep your data. Keep regular backup copies using Settings > Download Full Backup.

IMPORTANT
The app is designed for one person on a local laptop. It does not have online cloud sync or a login/password system. Do not expose the Flask development server to the public internet.
