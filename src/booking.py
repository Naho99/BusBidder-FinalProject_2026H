# Booking operations and recommendation explanations.
import secrets,string,sqlite3
from src.models import Booking
from src.logging_config import get_logger
log=get_logger('busbidder.application','application.log')

# Booking rules are separate from the graphical interface.
class BookingService:
    @staticmethod
    def generate_booking_reference():
        """Generate a booking reference using random digits and uppercase letters."""
        digits=''.join(secrets.choice(string.digits) for _ in range(4))
        letters=''.join(secrets.choice(string.ascii_uppercase) for _ in range(4))
        return f'BUS-{digits}-{letters}'
    @classmethod
    def create_booking(cls,traveller,offer,cancellation_policy=None,repository=None):
        """Validate an offer, reserve a seat, and return the confirmed booking."""
        if not traveller.evaluates_as_valid(offer): raise ValueError('Offer does not satisfy traveller constraints')
        policy=cancellation_policy or 'STANDARD'
        if repository is not None:
            for _ in range(10): 
                ref=cls.generate_booking_reference()
                try:
                    repository.reserve(ref,traveller,offer,policy)
                    offer.available_seats=repository.remaining(offer.offer_id)
                    break
                except sqlite3.IntegrityError as e:
                    if 'UNIQUE' not in str(e): raise
            else: raise RuntimeError('Could not generate unique booking reference')
        else:
            if offer.available_seats<1: raise ValueError('Sold out')
            offer.available_seats-=1;ref=cls.generate_booking_reference()
        booking=Booking(ref,traveller.traveller_id,offer.offer_id,offer.price_eur,policy)
        log.info('BOOKING_CONFIRMED reference=%s offer_id=%s seats_remaining=%s',ref,offer.offer_id,offer.available_seats)
        return booking
    @staticmethod
    def generate_explanation(scored_offer,company_name):
        """Explain the highest-ranked offer using its strongest and weakest scores."""
        o=scored_offer.offer;b=scored_offer.score_breakdown
        strongest=max(b,key=b.get);weakest=min(b,key=b.get)
        return (f'{company_name} ({o.offer_id}) ranks first for these preferences with {scored_offer.total_score:.1f}/100. '
                f'Strongest criterion: {strongest.replace("_score","")} ({b[strongest]:.1f}/100). '
                f'Trade-off: {weakest.replace("_score","")} ({b[weakest]:.1f}/100). '
                'Ranking depends on the selected weights and eligible alternatives.')
