# BusBidder Spain — Report draft / evidence guide

**Important:** This is a draft structure, not a completed assessed report. Verify all claims, add your own screenshots, observations, evaluation, and AI declaration before submission.

## 1. Requirements and interpretation
The platform uses five fictional companies and fifteen destinations. A traveller defines hard constraints (destination, date, budget, maximum transfers, seat availability and optional mandatory flexibility), then weights four soft criteria. Rejected offers are excluded before ranking. The dataset contains ten original examples and additional reproducible synthetic examples covering the remaining company–destination combinations.

## 2. Design and architecture
See `architecture.md`. Domain classes model entities and traveller constraints. The CSV loader rejects invalid records and logs reasons. The ranking service is independent of Tkinter. The booking service delegates persistent capacity updates to SQLite. A single transaction updates seat availability and inserts a booking, preventing a booking from being stored without a seat reduction.

## 3. Data validation
Structured identifiers use regex (`OFF-[0-9]{4}\\Z`, etc.), while dates and times use `datetime.strptime`. Numeric checks reject negative, non-finite or implausibly large values. Missing fields cause rejection. The system does not infer corrected prices from invalid data. Each accepted/rejected row is logged with its offer ID and original record. Sold-out offers may remain in the source dataset but are excluded from ranking.

## 4. Ranking model
After hard filtering, price and duration receive inverse min–max normalization, flexibility receives direct min–max normalization, and departure convenience declines linearly from 100 at the preferred time to 0 at four hours away. Scores are weighted and summed. The four-hour threshold is a design assumption; discuss its effect on travellers with asymmetric departure preferences. If all eligible offers have the same value for a criterion, they all receive 100 for that criterion. Deterministic tie-breaking uses score, price, duration, then offer ID.

## 5. Three traveller profiles
Run `python main.py` and paste verified tables for Elena (budget), Carlos (business) and Sofia (flexibility). Compare the top offers and explain which criteria changed their rankings. Include score breakdowns and any disadvantages. Do not claim one offer is objectively best.

## 6. Testing and reproducibility
Run `python -m unittest discover -s tests -v` and insert actual console output. Tests cover normal input, invalid rows, missing fields/files, budget/seat boundaries, four-criterion scoring, ties, deterministic reruns and persistent booking. Fixed fixture files and temporary SQLite databases isolate runs. Extend with GUI manual test screenshots and a table of expected versus observed results.

## 7. Evaluation and limitations
Relative min–max scores can change when another eligible offer is added. Synthetic schedules and prices do not represent real market conditions. Time convenience is symmetric and assumes a four-hour tolerance. Fixed travel dates limit the scenario. GUI has not been automatically tested in a graphical display. The app has no real payment processing or authentication. Discuss potentially unfair outcomes when weights or missing options disadvantage certain traveller needs.

## 8. Reproducibility and logging
README lists Python version, commands and dependencies. SQLite stores confirmed bookings and seat inventory across restarts; log files rotate at 1 MB with four backups. Describe whether this retention is sufficient for the educational setting and how real user data would require additional privacy protections.

## 9. AI assistance declaration
Describe accurately which code, tests, and documentation were AI-assisted, how you reviewed and tested them, and what you personally changed or verified. Do not claim unperformed testing.
