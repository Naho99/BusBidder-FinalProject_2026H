# BusBidder Spain — ACIT4420

A modular educational Python bus-offer marketplace. **All offers and companies are fictional.**

## Requirements
Python 3.10+; standard library only (Tkinter must be installed for GUI). No external pip packages.

## Run (from project root)
```bash
python main.py                 # reproducible CLI ranking demo, no automatic bookings
python main.py --gui           # interactive Tkinter search and booking
python -m unittest discover -s tests -v
```

On Windows, `py main.py --gui` also works if Python is registered with the launcher.

## Architecture
`frontend/booking_gui.py` → `src/` validation/ranking/booking → `database/db_manager.py` (SQLite); CSV source files in `data/`. See `docs/architecture.md`.

## Dataset
Five fictional companies, fifteen destinations and at least one offer per company–destination pair. Original ten example offers are retained; missing combinations are **deterministically synthesized for demonstration**, not actual timetables or market prices. All example offers have date 2026-12-15; update date and regenerate offers for other dates. `data_origin` distinguishes original/synthetic records.

## Scoring
Hard constraints (destination, budget, transfers, date, seats, optional required flexibility) are applied first. Eligible offers receive a 0–100 score for price and duration (lower better), flexibility (higher better), and departure convenience (within four hours of preferred time; wrap around midnight). The weighted sum uses nonnegative weights totaling 1. Equal criterion values all score 100 (no relative distinction). Ties break by lower price, shorter duration, then offer ID. Scores are relative to eligible offers, so changing the set can change rankings.

## Booking
GUI requires explicit offer selection and confirmation. SQLite uses atomic seat decrement and booking insert. Existing seat counts are not reset when the application restarts. Delete `database/busbidder.db` to reset the **demo database only**. Do not delete real data.

## Validation and logging
Invalid offers are rejected, not guessed/corrected. Accepted and rejected records with IDs and original fields are written to `logs/validation.log`. Ranking and booking events go to `logs/application.log`. Each rotates at 1 MB with four backups (about 5 MB per category); no time-based deletion. Bookings persist until manually cleared. No real payment information is collected.

## Testing
`unittest` uses fixed fixture data, expected scores, invalid/missing/boundary cases, SQLite temp databases and deterministic repeat tests. See `tests/`.

## AI assistance
This revised implementation and documentation were drafted with AI assistance. The student must inspect, test, understand, and disclose the assistance accurately in the final report.
