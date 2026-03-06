# ShiftSync – Staff Scheduling Web Application

ShiftSync is a web application designed to help managers efficiently organize and manage employee work schedules.

The system provides a weekly scheduling interface that allows managers to assign staff to shifts while automatically detecting conflicts such as double bookings or understaffed shifts.

---

## Features

- Weekly staff scheduling calendar
- Morning, Afternoon, and Evening shift management
- Automatic conflict detection for overlapping shifts
- Staff management system with full CRUD functionality
- Visual indicators for staff roles and assignments
- Export weekly schedules as PDF for printing

---

## Technologies Used

Backend
- Python
- FastAPI
- SQLite

Frontend
- HTML
- CSS
- Vanilla JavaScript
- Jinja2 Templates

---

## System Overview

ShiftSync helps managers plan and organize employee shifts in a clear and structured interface.

The application:
- stores staff data in a database
- allows managers to assign employees to shifts
- automatically detects scheduling conflicts
- provides visual feedback for understaffed or double-booked shifts
- allows schedules to be exported for offline use.

---

## Project Structure

```
main.py              # FastAPI application entry point
templates/           # HTML templates
static/              # CSS and JavaScript assets
database.db          # SQLite database
```

---

## Running the Project

1. Install dependencies

```
pip install -r requirements.txt
```

2. Start the application

```
python main.py
```

3. Open the browser

```
http://localhost:8000
```

---

## Author

Georgios Tsipis
