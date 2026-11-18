# CSV ingestion with explicit rejection and full-row validation logs.
import csv,json,re
from datetime import datetime
from math import isfinite
from src.models import Company,Offer
from src.logging_config import get_logger

log=get_logger('busbidder.validation','validation.log')
# Validate input records before using them in the marketplace
class DataValidationError(ValueError): pass
class InvalidRecordError(DataValidationError): pass
class DataLoader:
    OFFER_ID_PATTERN=re.compile(r'OFF-[0-9]{4}\Z')
    COMPANY_ID_PATTERN=re.compile(r'COMP-[0-9]{3}\Z')
    DESTINATION_ID_PATTERN=re.compile(r'DEST-[0-9]{3}\Z')
    @staticmethod
    def rows(path):
        """Read a CSV file and yield its records as dictionaries."""
        with open(path,encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not reader.fieldnames: raise DataValidationError('Missing CSV header')
            yield from reader
    @staticmethod
    def clean(row):
        """Remove surrounding whitespace and normalize empty CSV field values."""
        return {str(k).strip():str(v or '').strip() for k,v in row.items() if k is not None}
    @classmethod
    def load_destinations(cls, path):
        """Load valid destinations while rejecting invalid or duplicate records."""
        result = {}
    
        for i, raw in enumerate(cls.rows(path), 2):
            r = cls.clean(raw)
    
            try:
                did = r["destination_id"]
                name = r["destination_name"]
    
                if not cls.DESTINATION_ID_PATTERN.fullmatch(did):
                    raise InvalidRecordError("Invalid destination ID")
    
                if not name:
                    raise InvalidRecordError("Missing destination name")
    
                if did in result:
                    raise InvalidRecordError("Duplicate destination ID")
    
                result[did] = name
    
            except (ValueError, KeyError, TypeError) as e:
                log.warning(
                    "DESTINATION_REJECTED line=%s reason=%s record=%s",
                    i,
                    e,
                    json.dumps(r, ensure_ascii=False)
                )
    
        return result
    @classmethod
    def load_companies(cls,path):
        """Loads valid bus companies and reject records with invalid attributes."""
        result={}
        for i,raw in enumerate(cls.rows(path),2):
            r=cls.clean(raw)
            try:
                cid=r['company_id']; rating=float(r['rating'])
                if not cls.COMPANY_ID_PATTERN.fullmatch(cid) or not 0<=rating<=5 or not r['company_name'] or r['cancellation_policy'] not in ('Flexible','Moderate','Strict'):
                    raise InvalidRecordError('Invalid company attributes')
                if cid in result: raise InvalidRecordError('Duplicate company')
                result[cid]=Company(cid,r['company_name'],rating,r['cancellation_policy'])
            except (ValueError,KeyError,TypeError) as e:
                log.warning('COMPANY_REJECTED line=%s reason=%s record=%s',i,e,json.dumps(r,ensure_ascii=False))
        return result
    @classmethod
    def load_offers(cls,path,valid_companies=None,valid_destinations=None):
        """Validate bus offers and return accepted records with an error count."""
        companies=valid_companies if valid_companies is not None else {}
        destinations=valid_destinations if valid_destinations is not None else {}
        result=[]; errors=0; seen=set()
        for i,raw in enumerate(cls.rows(path),2):
            r=cls.clean(raw); oid=r.get('offer_id','UNKNOWN')
            try:
                if not cls.OFFER_ID_PATTERN.fullmatch(oid): raise InvalidRecordError('Invalid offer ID')
                if oid in seen: raise InvalidRecordError('Duplicate offer ID')
                
                if r['company_id'] not in companies or r['destination_id'] not in destinations: raise InvalidRecordError('Unknown company/destination')
                dep=datetime.strptime(r['departure_time'],'%H:%M');arr=datetime.strptime(r['arrival_time'],'%H:%M')
                date = r.get('travel_date') or '01-11-2026'
                datetime.strptime(date, '%d-%m-%Y')

                price=float(r['price_eur']); duration=float(r['duration_hours']); transfers=int(r['transfers']); 
                flex=int(r['flexibility_score']); seats=int(r['available_seats'])
                # Calculate journey duration, including overnight arrivals
                calculated_minutes = (arr - dep).total_seconds() / 60
                
                if calculated_minutes < 0:
                    calculated_minutes += 24 * 60
                
                recorded_minutes = duration * 60
                
                # Allow a one-minute tolerance for rounded durations
                if abs(calculated_minutes - recorded_minutes) > 1:
                    raise InvalidRecordError(
                        f"Journey duration mismatch: expected {calculated_minutes / 60:.2f} hours, "
                        f"received {duration:.2f} hours"
                    )
                if not all(map(isfinite,[price,duration])) or not (0<price<=10000 and 0<duration<=48 and 0<=transfers<=10 and 1<=flex<=5 and 0<=seats<=1000):
                    raise InvalidRecordError('Out-of-range numeric field')
                
                # Overnight arrivals are allowed; departure and arrival dates need not be identical.
                offer=Offer(oid,r['company_id'],r['destination_id'],r['departure_time'],r['arrival_time'],duration,price,transfers,flex,seats,date)
                result.append(offer)
                seen.add(oid)
                log.info('OFFER_ACCEPTED offer_id=%s record=%s',
                         oid,json.dumps(r,ensure_ascii=False))
            except (ValueError,KeyError,TypeError) as e:
                errors+=1;log.warning('OFFER_REJECTED offer_id=%s line=%s reason=%s record=%s',oid,i,e,json.dumps(r,ensure_ascii=False))
        return result,errors
