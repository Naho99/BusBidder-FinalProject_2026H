# Command line entry point; --gui launches the optional Tkinter window
import argparse
from pathlib import Path
from src.loader import DataLoader
from src.profiles import PROFILE_WEIGHTS
from src.models import Traveller
from src.ranking import OfferRanker
from src.metaprogramming import get_ranking_strategy
from src.booking import BookingService
from database.db_manager import BookingRepository
ROOT=Path(__file__).resolve().parent

PROFILES = [
    ("Elena (Budget)", "DEST-001", 50, 1, "08:00",
     tuple(PROFILE_WEIGHTS["Budget Traveler"].values())),

    ("Carlos (Business)", "DEST-001", 100, 0, "09:00",
     tuple(PROFILE_WEIGHTS["Business Traveler"].values())),

    ("Sofia (Flexible)", "DEST-001", 70, 1, "10:00",
     tuple(PROFILE_WEIGHTS["Flexible Traveler"].values())),
]

# Loads and validate the CSV data before starting the application.
def load_marketplace(repository=None):
    """Loads marketplace CSV data and synchronize seat availability when requested."""
    destinations=DataLoader.load_destinations(ROOT/'data'/'destinations.csv')
    companies=DataLoader.load_companies(ROOT/'data'/'companies.csv')
    offers,errors=DataLoader.load_offers(ROOT/'data'/'offers.csv',companies,destinations)
    if repository:
        repository.sync_offers(offers)
        for o in offers:o.available_seats=repository.remaining(o.offer_id)
    return destinations,companies,offers,errors
def run_pipeline():
    """Runs the command-line demonstration for the predefined traveller profiles."""
    repo=BookingRepository();destinations,companies,offers,errors=load_marketplace(repo)
    print(f'Loaded {len(companies)} companies, {len(destinations)} destinations, {len(offers)} offers; {errors} invalid.')
    for i,(name,destination,budget,transfers,time,weights) in enumerate(PROFILES,1):
        traveller=Traveller(f'TRV-{i:03}',name,destination,budget,transfers,time,dict(zip(Traveller.CRITERIA,weights)))
        ranked = get_ranking_strategy("weighted")(offers, traveller)
        print(f'\n{name}: {len(ranked)} eligible offers')
        for s in ranked[:5]: print(f'  {s.offer.offer_id} €{s.offer.price_eur:.2f} score={s.total_score} breakdown={s.score_breakdown}')
        if ranked:print(BookingService.generate_explanation(ranked[0],companies[ranked[0].offer.company_id].name))
    print('No bookings created in demo mode. Launch --gui to select and confirm a booking.')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gui',action='store_true');args=parser.parse_args()
    if args.gui:
        from frontend.booking_gui import launch
        launch()
    else:run_pipeline()
