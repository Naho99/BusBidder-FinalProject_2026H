# Transparent four-criterion weighted-sum ranking.
from dataclasses import dataclass
from datetime import datetime
from src.models import Offer, Traveller
from src.logging_config import get_logger
from src.metaprogramming import register_ranking_strategy

log = get_logger('busbidder.application', 'application.log')


@dataclass
class ScoredOffer:
    offer: Offer
    total_score: float
    score_breakdown: dict


# Keep only eligible offers, then rank them by the traveler's priorities.
class OfferRanker:

    @staticmethod
    def filter_hard_constraints(offers, traveller):
        """Return offers that satisfy the traveller's mandatory requirements."""
        accepted = []

        for offer in offers:
            if traveller.evaluates_as_valid(offer):
                accepted.append(offer)
            else:
                log.info(
                    'OFFER_FILTERED offer_id=%s traveller=%s',
                    offer.offer_id,
                    traveller.traveller_id
                )

        return accepted

    @classmethod
    def rank_offers(cls, offers, traveller):
        """Calculate weighted scores and sort eligible offers by their ranking."""
        valid = cls.filter_hard_constraints(offers, traveller)

        if not valid:
            return []

        prices = [x.price_eur for x in valid]
        durations = [x.duration_hours for x in valid]
        flexes = [x.flexibility_score for x in valid]

        def low(value, values):
            """Normalize values to a 0–100 score where lower values are preferred."""
            minimum = min(values)
            maximum = max(values)

            if minimum == maximum:
                return 100.0

            score = 100 * (maximum - value) / (maximum - minimum)
            return score

        def high(value, values):
            """Normalize values to a 0–100 score where higher values are preferred."""
            minimum = min(values)
            maximum = max(values)

            if minimum == maximum:
                return 100.0

            score = 100 * (value - minimum) / (maximum - minimum)
            return score

        preferred = datetime.strptime(
            traveller.preferred_departure_time, '%H:%M'
        )

        result = []

        for o in valid:
            departure = datetime.strptime(o.departure_time, '%H:%M')

            delta = abs((departure - preferred).total_seconds() / 60)
            delta = min(delta, 1440 - delta)  # Midnight wraps around

            breakdown = {
                'price_score': low(o.price_eur, prices),
                'duration_score': low(o.duration_hours, durations),
                'time_score': max(0.0, 100 * (1 - delta / 240)),
                'flexibility_score': high(o.flexibility_score, flexes)
            }

            total = sum(
                traveller.weights[k] * breakdown[k + '_score']
                for k in traveller.CRITERIA
            )

            result.append(
                ScoredOffer(
                    o,
                    round(total, 2),
                    {k: round(v, 2) for k, v in breakdown.items()}
                )
            )

        # Sort by score, price, duration, and offer ID.
        result.sort(
            key=lambda x: (
                -x.total_score,
                x.offer.price_eur,
                x.offer.duration_hours,
                x.offer.offer_id
            )
        )

        log.info(
            'RANKING_COMPLETED traveller=%s ranking=%s',
            traveller.traveller_id,
            [(x.offer.offer_id, x.total_score) for x in result]
        )
        return result
    
@register_ranking_strategy("weighted")
def weighted_ranking(offers, traveller):
    """Execute the registered weighted ranking strategy."""
    return OfferRanker.rank_offers(offers, traveller)