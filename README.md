# BusBidder Spain
 
 BusBidder Spain is a Python application for comparing and booking bus tickets in Spain. The destination starts from Madrid to 15 other destinations/cities in Spain. It filters offers based on a traveler's requirements and ranks the remaining options by price, journey duration, departure time and ticket flexibility.
# Requirements
- Python 3.10 or newer
- Tkinter for the graphical interface (included with Python), but ensure 
- No additional Python packages are required
# How to run
Open a terminal in the project folder and run:
- python main.py --gui 
(tkinter needed)

Enter your travel details, select a traveller profile, and click Search & Rank. Select an offer from the results and click Confirm selected booking to reserve a seat.

The included example offers use the travel date 01-11-2026, so use this date when trying the application.

To view the rankings for the three example traveller profiles in the terminal instead, run:

- python main.py

# Tests
Run the automated tests with
- python -m unittest discover -s tests -v


# Project files
- main.py — starts the program.
- frontend/booking_gui.py — graphical booking interface.
- src/ — data validation, models, ranking and booking logic.
- database/db_manager.py — saves bookings and updates available seats using SQLite.
- data/ — fictional companies, destinations and bus offers in CSV files.
- tests/ — automated unit tests
- logs/ — application and validation logs created during use.
# Notes
The graphical interface provides Budget, Business, and Flexible traveller profiles with predefined ranking weights. Users can adjust their ranking preferences.

Successful bookings are stored locally in an SQLite database, and the number of available seats decreases after each confirmed booking.