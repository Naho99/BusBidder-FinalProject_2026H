# Marketplace entities and traveller constraints.

from dataclasses import dataclass
from datetime import datetime
from math import isfinite

@dataclass
class Company:
    company_id: str
    name: str
    rating: float
    cancellation_policy: str

@dataclass
class Offer:
    offer_id: str
    company_id: str
    destination_id: str
    departure_time: str
    arrival_time: str
    duration_hours: float
    price_eur: float
    transfers: int
    flexibility_score: int
    available_seats: int
    travel_date: str = '01-11-2026'

# A traveler stores both mandatory limits and ranking preferences.
class Traveller:
    CRITERIA = ('price', 'duration', 'time', 'flexibility')

    """Validates and store the traveller's constraints and preference weights."""
    def __init__(self, traveller_id, name, target_destination_id,
                 max_budget_eur, max_transfers, preferred_departure_time,
                 weights, travel_date=None, require_flexible=False):

        try:
            if set(weights) != set(self.CRITERIA):
                raise ValueError("Invalid ranking criteria")

            weights = {
                key: float(value)
                for key, value in weights.items()
            }

            for value in weights.values():
                if not isfinite(value):
                    raise ValueError("Weights must be finite numbers")
            
                if value < 0 or value > 1:
                    raise ValueError("Each weight must be between 0 and 1")
            
            if abs(sum(weights.values()) - 1.0) > 0.000001:
                raise ValueError("Weights must add up to 1.0")



        except (TypeError, ValueError) as e:
            raise ValueError(
                "Four nonnegative weights must total 1.0"
            ) from e

        try:
            max_budget_eur = float(max_budget_eur)
            
            transfers_value = float(max_transfers)
            
            if not isfinite(transfers_value) or not transfers_value.is_integer():
                raise ValueError("Transfers must be a whole number")
            
            max_transfers = int(transfers_value)
            
        
            if (
                not isfinite(max_budget_eur)
                or max_budget_eur <= 0
                or max_transfers < 0
            ):
                raise ValueError("Invalid budget or transfers")
        
        except (ValueError, TypeError) as e:
            raise ValueError(
                "Budget must be positive and transfers must be nonnegative"
            ) from e

        datetime.strptime(preferred_departure_time, '%H:%M')

        if travel_date:
            datetime.strptime(travel_date, '%d-%m-%Y')

        self.traveller_id = traveller_id
        self.name = name
        self.target_destination_id = target_destination_id
        self.max_budget_eur = max_budget_eur
        self.max_transfers = max_transfers
        self.preferred_departure_time = preferred_departure_time
        self.weights = weights
        self.travel_date = travel_date
        self.require_flexible = require_flexible

    def evaluates_as_valid(self, offer):
        """Check whether an offer satisfies all mandatory traveller constraints."""
        return (
            offer.destination_id == self.target_destination_id
            and offer.price_eur <= self.max_budget_eur
            and offer.transfers <= self.max_transfers
            and offer.available_seats > 0
            and (not self.travel_date or offer.travel_date == self.travel_date)
            and (not self.require_flexible or offer.flexibility_score >= 4)
        )

@dataclass
class Booking:
    booking_reference: str
    traveller_id: str
    offer_id: str
    final_price_eur: float
    cancellation_policy: str
    status: str = 'CONFIRMED'
