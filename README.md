# BusBidder Spain
 
 BusBidder Spain is a Python application for comparing and booking bus tickets in Spain. It filters offers based on a traveler's requirements and ranks the remaining options by price, journey duration, departure time and ticket flexibility.
# Requirements
- Python 3.10 or newer
- Tkinter for the graphical interface (usually included with Python) If not, install it as a extenstion on marketplace (Tkinter)
- No additional Python packages are required
# How to run
Open a terminal in the project folder and run:
- python main.py --gui 

Remember to enter your travel details, choose a traveler profile, and click Search & Rank. Select an offer and click Confirm selected booking to book a seat.
The included example offers use the travel date 01-11-2026, so use this date when trying the application.

To view the three example traveler rankings in the terminal instead:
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
- tests/ — automated tests and sample test data.
- logs/ — application and validation logs created during use.
# Notes
The GUI uses Budget, Business and Flexible traveler profiles with predefined ranking weights. Successful bookings are stored locally, and available seats decrease after booking.