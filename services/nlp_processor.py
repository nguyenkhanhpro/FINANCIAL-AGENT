import re
from datetime import datetime, timedelta
from utils.validators import validate_symbol, SUPPORTED_TIMEFRAMES
import logging

logger = logging.getLogger(__name__)

def parse_intent(question: str):
    q = question.lower().strip()
    logger.info(f"Parsing intent: {q}")
    
    intent_map = [
        ("shareholders", ["co dong", "co dong lon", "so huu co phan", "dau tu lon"]),
        ("officers", ["ban lanh dao", "lanh dao", "ban giam doc", "hoi dong quan tri", "chu tich", "giam doc"]),
        ("subsidiaries", ["cong ty con", "cong ty lien ket", "lien ket", "cong ty truc thuoc", "doanh nghiep con"]),
        ("company_info", ["thong tin cong ty", "gioi thieu cong ty", "thong tin co ban", "tong quan cong ty"]),
        ("price", ["gia", "gia co phieu", "ohlcv", "khoi luong", "gia dong cua", "gia mo cua", "bieu do gia"]),
        ("sma", ["sma", "trung binh dong", "moving average"]),
        ("rsi", ["rsi", "chi so suc manh", "rsi indicator"])
    ]
    
    for intent, keywords in intent_map:
        for keyword in keywords:
            if keyword in q:
                logger.info(f"Intent detected: {intent} (keyword: {keyword})")
                return intent
                
    return "price"

def extract_symbol(question: str):
    q_upper = question.upper()
    logger.info(f"Extracting symbol from: {q_upper}")
    
    blacklist = {
        "OHLCV", "SMA", "RSI", "EMA", "MA", "MACD", 
        "VNINDEX", "VN30", "INDEX", "TCBS", "VNX", "ALL",
        "CHO", "BAN", "CON", "LON", "THONG", "TIN", 
        "1D", "1H", "4H", "1M", "1W", "1", "5", "15", "30"
    }
    
    candidates = re.findall(r"\b[A-Z]{2,4}\b", q_upper)
    logger.info(f"Symbol candidates: {candidates}")
    
    for candidate in candidates:
        if (candidate not in blacklist and 
            not candidate.isdigit() and
            len(candidate) >= 2 and
            validate_symbol(candidate)):
            logger.info(f"Valid symbol found: {candidate}")
            return candidate
    
    for common_symbol in ['VCB', 'FPT', 'VIC', 'HPG', 'VNM', 'TCB']:
        if common_symbol in q_upper:
            logger.info(f"Using common symbol: {common_symbol}")
            return common_symbol
            
    logger.warning("No valid symbol found")
    return None

def extract_timeframe(question: str):
    q = question.lower()
    
    for pattern, timeframe in SUPPORTED_TIMEFRAMES.items():
        if pattern in q:
            logger.info(f"Timeframe detected: {timeframe} (from pattern: {pattern})")
            return timeframe
    
    logger.info("Using default timeframe: 1D")
    return '1D'

def extract_window_size(question: str):
    q = question.lower()
    
    sma_pattern1 = re.search(r'sma(\d+)', q)
    if sma_pattern1:
        return int(sma_pattern1.group(1))
    
    sma_pattern2 = re.search(r'sma\s*(\d+)', q)
    if sma_pattern2:
        return int(sma_pattern2.group(1))
    
    sma_pattern3 = re.search(r'(?:trung binh|trung binh dong)\s*(\d+)', q)
    if sma_pattern3:
        return int(sma_pattern3.group(1))
    
    rsi_pattern = re.search(r'rsi\s*(\d+)', q)
    if rsi_pattern:
        return int(rsi_pattern.group(1))
    
    return 14

def extract_date_range(question: str):
    q = question.lower()
    
    week_match = re.search(r'(\d+)\s*tuan', q)
    if week_match:
        weeks = int(week_match.group(1))
        end = datetime.now()
        start = end - timedelta(weeks=weeks)
        return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")
    
    day_match = re.search(r'(\d+)\s*ngay', q)
    if day_match:
        days = int(day_match.group(1))
        end = datetime.now()
        start = end - timedelta(days=days)
        return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")
    
    month_patterns = [
        r'thang\s*(\d{1,2})\s*\/?\s*(\d{4})',
        r'(\d{1,2})\s*\/\s*(\d{4})',
        r'thang\s*(\d{1,2})\s*nam\s*(\d{4})'
    ]
    
    for pattern in month_patterns:
        match = re.search(pattern, q)
        if match:
            month, year = int(match.group(1)), int(match.group(2))
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
            else:
                end_date = datetime(year, month + 1, 1) - timedelta(days=1)
            return start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")
    
    special_cases = {
        '1 tuan': 7, '1 tuan gan nhat': 7,
        '2 tuan': 14, '2 tuan gan nhat': 14,
        '1 thang': 30, '1 thang gan nhat': 30,
        '3 thang': 90, '3 thang gan nhat': 90
    }
    
    for pattern, days in special_cases.items():
        if pattern in q:
            end = datetime.now()
            start = end - timedelta(days=days)
            return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")
    
    end = datetime.now()
    start = end - timedelta(days=30)
    return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")

def extract_limit(question: str):
    match = re.search(r'(\d+)\s*ngay', question)
    return int(match.group(1)) if match else 10