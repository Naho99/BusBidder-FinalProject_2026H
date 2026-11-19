# BusBidder Spain
 
 BusBidder Spain is a Python application for comparing and booking bus tickets in Spain. The destination starts from Madrid to 15 other destinations across Spain. 
 
 It filters offers based on a traveler's requirements and ranks the remaining options by price, journey duration, departure time and ticket flexibility.
## Requirements

- Python 3.10 or newer
- Tkinter for the graphical user interface
- No additional Python packages are required

## How to run- Open a terminal in the project folder and run:
```bash
python main.py --gui 
```
Enter your travel details, select a traveller profile, and click Search & Rank. Select an offer from the results and click Confirm selected booking to reserve a seat. The included example offers use the travel date 01-11-2026 (DD-MM-YYYY), so use this date when testing the application.

## To view the rankings for the three example traveller profiles in the terminal instead, run:
```bash
python main.py
```
## Automated testing
Run the automated tests with
```bash
python -m unittest discover -s tests -v
```

The project includes 16 automated tests covering data validation, ranking behaviour, preference weights, booking persistence, database rollback, and error handling.

## Project files
- main.py — Application entry point and command-line demonstration.
- frontend/booking_gui.py — Tkinter graphical interface.
- src/models.py — Data models and traveller requirements.
- src/loader.py — CSV loading and validation.
- src/ranking.py — Filtering and weighted ranking.
- src/profiles.py — Predefined traveller preference weights.
- src/booking.py — Booking service.
- src/metaprogramming.py — Ranking strategy registration.
- src/logging_config.py — Logging configuration.
- database/db_manager.py — SQLite booking storage and seat availability.
- data/ — Fictional marketplace CSV datasets.
- tests/ — Automated tests.

## Booking and Data Storage

Bookings are simulated and do not involve real payments or transport operators.

Confirmed bookings are stored locally using SQLite. Each successful booking decreases the available seat count for the selected offer. Booking information and updated seat availability persist between application sessions.

Application logs are generated during execution to record important events and validation errors.

## Limitations

The application uses fictional bus data for demonstration and testing purposes. It does not retrieve live bus schedules or connect to real booking services.