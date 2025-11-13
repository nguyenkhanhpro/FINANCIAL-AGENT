from vnstock import Company, Quote
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from utils.validators import validate_symbol
from utils.json_utils import clean_data_for_json, safe_float_conversion
import logging

logger = logging.getLogger(__name__)

def safe_company_call(symbol, func_name):
    try:
        logger.info(f"Calling {func_name} for {symbol}")
        company = Company(symbol=symbol, source='TCBS')
        
        if func_name == 'overview':
            result = company.overview()
        elif func_name == 'shareholders':
            result = company.shareholders()
        elif func_name == 'officers':
            result = company.officers(filter_by='working')
        elif func_name == 'subsidiaries':
            result = company.subsidiaries(filter_by='all')
        else:
            return f"Ham {func_name} khong duoc ho tro"
        
        if result is None:
            return f"Khong co du lieu {func_name} cho {symbol}"
            
        if hasattr(result, 'to_dict'):
            result_dict = result.to_dict(orient='records')
        elif isinstance(result, pd.DataFrame):
            result_dict = result.to_dict(orient='records')
        elif isinstance(result, list):
            result_dict = result
        else:
            result_dict = str(result)
        
        return clean_data_for_json(result_dict)
            
    except Exception as e:
        error_msg = f"Loi khi lay {func_name} cua {symbol}: {str(e)}"
        logger.error(error_msg)
        return error_msg

def safe_price_call(symbol, start=None, end=None, limit=None, interval='1D'):
    try:
        logger.info(f"Getting price for {symbol} from {start} to {end}, interval: {interval}")
        
        symbol = symbol.upper().strip()
        if not validate_symbol(symbol):
            return f"Ma {symbol} khong hop le hoac khong duoc ho tro"
        
        end_date = datetime.now()
        if not end:
            end = end_date.strftime("%Y-%m-%d")
        
        if not start:
            if limit:
                if interval in ['1', '5', '15', '30']:
                    start_date = end_date - timedelta(days=7)
                else:
                    start_date = end_date - timedelta(days=limit * 2)
            else:
                if interval in ['1', '5', '15', '30']:
                    start_date = end_date - timedelta(days=7)
                elif interval in ['1H', '4H']:
                    start_date = end_date - timedelta(days=30)
                else:
                    start_date = end_date - timedelta(days=30)
            start = start_date.strftime("%Y-%m-%d")
        
        try:
            quote = Quote(symbol=symbol, source='TCBS')
            df = quote.history(start=start, end=end, interval=interval, to_df=True)
        except Exception as e:
            logger.warning(f"TCBS failed: {e}")
            try:
                quote = Quote(symbol=symbol, source='VND')
                df = quote.history(start=start, end=end, interval=interval, to_df=True)
            except Exception as e2:
                logger.error(f"All sources failed: {e2}")
                return f"Khong the ket noi den nguon du lieu cho {symbol}"
        
        if df is None or (hasattr(df, 'empty') and df.empty):
            return f"Khong co du lieu gia cho {symbol} tu {start} den {end}"
        
        if hasattr(df, 'reset_index'):
            df = df.reset_index()
        
        if hasattr(df, 'to_dict'):
            records = df.to_dict(orient='records')
        else:
            records = df
        
        if limit and isinstance(records, list):
            records = records[-limit:]
        
        cleaned_records = []
        for record in records:
            cleaned_record = {}
            for key, value in record.items():
                if isinstance(value, (int, float, np.number)):
                    cleaned_record[key] = safe_float_conversion(value)
                else:
                    cleaned_record[key] = clean_data_for_json(value)
            cleaned_records.append(cleaned_record)
            
        return cleaned_records
        
    except Exception as e:
        error_msg = f"Loi ket noi du lieu {symbol}: {str(e)}"
        logger.error(error_msg)
        return error_msg