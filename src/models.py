"""Marketplace entities and traveller constraints."""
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
    travel_date: str = '2026-12-15'

# A traveler stores both mandatory limits and ranking preferences.
class Traveller:
    CRITERIA = ('price','duration','time','flexibility')
    def __init__(self, traveller_id, name, target_destination_id, max_budget_eur,
                 max_transfers, preferred_departure_time, weights, travel_date=None,
                 require_flexible=False):
        if set(weights) != set(self.CRITERIA) or any(not isfinite(float(v)) or not 0 <= float(v) <= 1 for v in weights.values()) or abs(sum(weights.values())-1)>1e-6:
            raise ValueError('Four nonnegative weights (price, duration, time, flexibility) must total 1.0')
        if not isfinite(float(max_budget_eur)) or max_budget_eur <= 0 or max_transfers < 0:
            raise ValueError('Invalid budget or transfers')
        datetime.strptime(preferred_departure_time,'%H:%M')
        if travel_date: datetime.strptime(travel_date,'%Y-%m-%d')
        self.traveller_id=traveller_id; self.name=name; self.target_destination_id=target_destination_id
        self.max_budget_eur=max_budget_eur; self.max_transfers=max_transfers
        self.preferred_departure_time=preferred_departure_time; self.weights=weights
        self.travel_date=travel_date; self.require_flexible=require_flexible
    def evaluates_as_valid(self, offer):
        return (offer.destination_id==self.target_destination_id and offer.price_eur<=self.max_budget_eur
                and offer.transfers<=self.max_transfers and offer.available_seats>0
                and (not self.travel_date or offer.travel_date==self.travel_date)
                and (not self.require_flexible or offer.flexibility_score>=4))

@dataclass
class Booking:
    booking_reference: str
    traveller_id: str
    offer_id: str
    final_price_eur: float
    cancellation_policy: str
    status: str = 'CONFIRMED'
