# Architecture and decision rationale

```text
Traveller -> Tkinter form -> Traveller validation -> DataLoader CSV ingestion
                                  |                    |
                                  v                    v
                           Hard constraints       validation.log
                                  |
                                  v
                         Weighted OfferRanker -> application.log
                                  |
                           Select offer in GUI
                                  |
                                  v
                         BookingService -> SQLite transaction
                                            | offers(seats)
                                            | bookings
                                            | booking_events
```

- **Dataclasses:** simple records avoid boilerplate; Traveller owns hard-constraint rules.
- **Regex:** fixed IDs (`OFF-` followed by four digits) are structural; `datetime.strptime` handles real date/time semantics.
- **Invalid data:** reject and log full source record instead of silently inventing prices or schedules.
- **Weighted sum:** transparent multi-criteria ranking; all four criteria normalized to 0–100, weights sum to one. Subjective weights and min-max sensitivity are limitations.
- **Time score:** linear decrease to zero for departures four hours from preferred time; convenient but assumes symmetric tolerance for earlier/later departures.
- **Persistence:** SQLite avoids losing bookings and allows atomic seat updates. CSV remains an import-only source.
- **Logging:** rotating files limit disk growth; complete raw rows are educational evidence and should not include real personal data.
- **Metaprogramming:** existing `src/metaprogramming.py` offers a decorator registry and bounded descriptor; a registry supports adding strategies without editing the ranker.
- **Fairness:** min-max scores depend on eligible alternatives, synthetic prices do not represent real providers, and travelers may disagree with default weight choices.
