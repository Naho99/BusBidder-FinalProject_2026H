# Bounded log retention: five 1 MB files per category.
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def get_logger(name, filename):
    """Creates or retrieves a logger with rotating file output."""
    logger=logging.getLogger(name)
    if not logger.handlers:
        (ROOT/'logs').mkdir(exist_ok=True)
        handler=RotatingFileHandler(ROOT/'logs'/filename,maxBytes=1_000_000,backupCount=4,encoding='utf-8')
        handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)s | %(message)s'))
        logger.addHandler(handler);logger.setLevel(logging.INFO);logger.propagate=False
    return logger
