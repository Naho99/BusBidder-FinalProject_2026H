"""Deterministic normal, invalid, missing and boundary tests."""
import sqlite3
import csv,tempfile,unittest
import src.ranking
from src.metaprogramming import (
    RANKING_STRATEGIES,
    get_ranking_strategy,
    register_ranking_strategy
)
from pathlib import Path
from main import load_marketplace
from src.loader import DataLoader
from src.models import Traveller,Offer
from src.ranking import OfferRanker
from src.booking import BookingService
from database.db_manager import BookingRepository

class BusBidderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dest,cls.companies,cls.offers,cls.errors=load_marketplace()
    def traveller(self,**kw):
        args=dict(traveller_id='TRV-001',name='Test',target_destination_id='DEST-001',max_budget_eur=100,
                  max_transfers=1,preferred_departure_time='08:00',weights={'price':.4,'duration':.25,'time':.15,'flexibility':.2},travel_date='01-11-2026')
        args.update(kw);return Traveller(**args)
    def test_normal_dataset(self):
        self.assertEqual(len(self.companies),5);self.assertEqual(len(self.dest),15)
        self.assertGreaterEqual(len(self.offers),75);self.assertEqual(self.errors,0)
    def test_reproducibility(self):
        t=self.traveller();a=OfferRanker.rank_offers(self.offers,t);b=OfferRanker.rank_offers(self.offers,t)
        self.assertEqual([(x.offer.offer_id,x.total_score) for x in a],[(x.offer.offer_id,x.total_score) for x in b])
        
    def test_invalid_weights(self):
        for weights in ({'price':.5,'duration':.5,'flexibility':0}, {'price':1.1,'duration':-.1,'time':0,'flexibility':0}):
            with self.subTest(weights=weights),self.assertRaises(ValueError):self.traveller(weights=weights)

    def test_boundary_budget_and_seats(self):
        o=Offer('OFF-9001','COMP-001','DEST-001','08:00','14:00',6,50,0,5,1)
        self.assertTrue(self.traveller(max_budget_eur=50).evaluates_as_valid(o))
        self.assertFalse(self.traveller(max_budget_eur=49.99).evaluates_as_valid(o))
        o.available_seats=0;self.assertFalse(self.traveller().evaluates_as_valid(o))
        
    def test_time_convenience(self):
        a=Offer('OFF-9001','COMP-001','DEST-001','08:00','14:00',6,40,0,5,2)
        b=Offer('OFF-9002','COMP-001','DEST-001','12:00','18:00',6,40,0,5,2)
        t=self.traveller(weights={'price':0,'duration':0,'time':1,'flexibility':0})
        result=OfferRanker.rank_offers([b,a],t)
        self.assertEqual(result[0].offer.offer_id,a.offer_id)
        self.assertEqual(result[0].total_score,100)
        self.assertEqual(result[1].total_score,0)

    def test_invalid_and_duplicate_destinations(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "destinations.csv"
    
            path.write_text(
                "destination_id,destination_name\n"
                "DEST-001,Barcelona\n"
                "INVALID,Unknown\n"
                "DEST-001,Duplicate Barcelona\n"
                "DEST-002,\n"
                "DEST-003,Valencia\n",
                encoding="utf-8"
            )
    
            destinations = DataLoader.load_destinations(path)
    
            self.assertEqual(len(destinations), 2)
            self.assertEqual(destinations["DEST-001"], "Barcelona")
            self.assertEqual(destinations["DEST-003"], "Valencia")
            self.assertNotIn("DEST-002", destinations)
    

    
    def test_ranking_strategy_registration(self):
        """Check that the weighted strategy is registered correctly."""
        self.assertIn("weighted", RANKING_STRATEGIES)
    
        strategy = get_ranking_strategy("weighted")
    
        self.assertTrue(callable(strategy))
        self.assertEqual(strategy.__name__, "weighted_ranking")
    
    def test_duplicate_ranking_strategy(self):
        """Check that duplicate strategy names are rejected."""
    
        with self.assertRaises(ValueError):
            @register_ranking_strategy("weighted")
            def duplicate_strategy(offers, traveller):
                return []

    def test_invalid_ranking_strategy(self):
        """Check that unknown strategies are rejected."""
        with self.assertRaises(ValueError):
            get_ranking_strategy("nonexistent_strategy")

    def test_invalid_and_missing_rows(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'offers.csv'
            fields=['offer_id','company_id','destination_id','departure_time','arrival_time','duration_hours','price_eur','transfers','flexibility_score','available_seats','travel_date']
            base=dict(zip(fields,['OFF-9001','COMP-001','DEST-001','08:00','14:00','6','40','0','5','2','01-11-2026']))
            rows=[base,{**base,'offer_id':'BAD-9002'},{**base,'offer_id':'OFF-9003','price_eur':''},{**base,'offer_id':'OFF-9004','departure_time':'25:90'},{**base,'offer_id':'OFF-9005','available_seats':'-1'}]
            with path.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
            offers,errors=DataLoader.load_offers(path,self.companies,self.dest)
            self.assertEqual(len(offers),1);self.assertEqual(errors,4)
    
    def test_duplicate_booking_reference_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            repo = BookingRepository(Path(d) / "bookings.db")
    
            offer = Offer(
                "OFF-9002", "COMP-001", "DEST-001",
                "08:00", "14:00", 6, 40, 0, 5, 2
            )
    
            repo.sync_offers([offer])
            traveller = self.traveller()
    
            repo.reserve("BUS-1234-ABCD", traveller, offer, "Flexible")
            self.assertEqual(repo.remaining(offer.offer_id), 1)
    
            with self.assertRaises(sqlite3.IntegrityError):
                repo.reserve("BUS-1234-ABCD", traveller, offer, "Flexible")
    
            self.assertEqual(repo.remaining(offer.offer_id), 1)

    def test_invalid_transfer_limits(self):
        weights = {
            "price": 0.4,
            "duration": 0.3,
            "time": 0.2,
            "flexibility": 0.1
        }
    
        for transfers in [1.5, -1, "invalid", float("inf")]:
            with self.subTest(transfers=transfers):
                with self.assertRaises(ValueError):
                    Traveller(
                        "TRV-TEST",
                        "Test Traveler",
                        "DEST-001",
                        100,
                        transfers,
                        "09:00",
                        weights
                    )   

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):DataLoader.load_offers('/definitely/missing/offers.csv',self.companies,self.dest)
    def test_persistent_booking_and_sold_out(self):
        with tempfile.TemporaryDirectory() as d:
            repo=BookingRepository(Path(d)/'bookings.db')
            o=Offer('OFF-9001','COMP-001','DEST-001','08:00','14:00',6,40,0,5,1)
            repo.sync_offers([o]);t=self.traveller()
            booking=BookingService.create_booking(t,o,'Flexible',repo)
            self.assertEqual(repo.remaining(o.offer_id),0)
            self.assertTrue(booking.booking_reference.startswith('BUS-'))
            self.assertEqual(BookingRepository(Path(d)/'bookings.db').remaining(o.offer_id),0)
            with self.assertRaises(ValueError):BookingService.create_booking(t,o,'Flexible',repo)
    def test_unknown_offer_raises_error(self):
            with tempfile.TemporaryDirectory() as d:
                repo = BookingRepository(Path(d) / "bookings.db")
    
                with self.assertRaises(ValueError):
                    repo.remaining("UNKNOWN-OFFER")
    def test_tie_break(self):
        a=Offer('OFF-9001','COMP-001','DEST-001','08:00','14:00',6,40,0,5,1)
        b=Offer('OFF-9002','COMP-001','DEST-001','08:00','14:00',6,40,0,5,1)
        self.assertEqual(OfferRanker.rank_offers([b,a],self.traveller())[0].offer.offer_id,'OFF-9001')
if __name__=='__main__':unittest.main()
