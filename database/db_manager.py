# SQLite persistence: atomic capacity changes and unique bookings.
import sqlite3
from contextlib import contextmanager
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEFAULT_DB=ROOT/'database'/'busbidder.db'
# SQLite stores bookings and remaining seats across application restarts.
class BookingRepository:
    """Sets the database path and initialize the required tables."""
    def __init__(self,path=DEFAULT_DB):
        
        self.path=str(path);self.initialize()
    @contextmanager
    def connect(self):
        """Commit on success, roll back on error, and always close the SQLite file."""
        con = sqlite3.connect(self.path, timeout=10)
        try:
            con.execute('PRAGMA foreign_keys=ON')
            with con:
                yield con
        finally:
            con.close()
    def initialize(self):
        """Create the database tables for offers, bookings, and booking events."""
        with self.connect() as con:
            con.execute('CREATE TABLE IF NOT EXISTS offers (offer_id TEXT PRIMARY KEY, seats INTEGER NOT NULL CHECK(seats>=0))')
            con.execute('CREATE TABLE IF NOT EXISTS bookings (reference TEXT PRIMARY KEY, traveller_id TEXT NOT NULL, offer_id TEXT NOT NULL REFERENCES offers(offer_id), price REAL NOT NULL, cancellation_policy TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)')
            con.execute('CREATE TABLE IF NOT EXISTS booking_events (id INTEGER PRIMARY KEY, reference TEXT, offer_id TEXT, event TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)')
    def sync_offers(self,offers):
        """Insert new offers without resetting previously stored seat availability."""
        with self.connect() as con:
            con.executemany('INSERT OR IGNORE INTO offers(offer_id,seats) VALUES (?,?)',[(o.offer_id,o.available_seats) for o in offers])
    def remaining(self, offer_id):
        """Return the remaining seats for an offer or raise an error if unknown."""
        with self.connect() as con:
            row = con.execute(
                "SELECT seats FROM offers WHERE offer_id = ?",
                (offer_id,)
            ).fetchone()
    
            if row is None:
                raise ValueError(
                    f"Offer '{offer_id}' was not found in the database."
                )
    
            return row[0]
    def reserve(self,reference,traveller,offer,policy):
        """Atomically reserve a seat, store the booking, and record the event."""
        with self.connect() as con:
            con.execute('BEGIN IMMEDIATE')
            changed=con.execute('UPDATE offers SET seats=seats-1 WHERE offer_id=? AND seats>0',(offer.offer_id,))
            if changed.rowcount!=1: raise ValueError('Offer unavailable or sold out')
            con.execute('INSERT INTO bookings(reference,traveller_id,offer_id,price,cancellation_policy,status) VALUES (?,?,?,?,?,?)',(reference,traveller.traveller_id,offer.offer_id,offer.price_eur,policy,'CONFIRMED'))
            con.execute('INSERT INTO booking_events(reference,offer_id,event) VALUES (?,?,?)',(reference,offer.offer_id,'BOOKING_CONFIRMED'))
