import pandas as pd
import numpy as np
from utils.json_utils import safe_float_conversion, clean_data_for_json
import logging

logger = logging.getLogger(__name__)

def calculate_sma(data, window):
    try:
        if isinstance(data, list) and len(data) > 0:
            df = pd.DataFrame(data)
            
            if 'close' not in df.columns:
                return "Khong tim thay du lieu gia dong cua"
            
            df['close_clean'] = df['close'].apply(safe_float_conversion)
            df = df.dropna(subset=['close_clean'])
            
            if len(df) == 0:
                return "Khong co du lieu gia hop le de tinh SMA"
            
            df['SMA'] = df['close_clean'].rolling(window=window, min_periods=1).mean()
            df['SMA'] = df['SMA'].apply(safe_float_conversion)
            
            result_records = []
            for _, row in df.iterrows():
                record = {}
                for col in df.columns:
                    if col != 'close_clean':
                        record[col] = safe_float_conversion(row[col]) if isinstance(row[col], (int, float, np.number)) else clean_data_for_json(row[col])
                result_records.append(record)
            
            return result_records
        else:
            return data
    except Exception as e:
        logger.error(f"Loi tinh SMA: {e}")
        return f"Loi tinh SMA: {str(e)}"

def calculate_rsi(data, window):
    try:
        if isinstance(data, list) and len(data) > 0:
            df = pd.DataFrame(data)
            
            if 'close' not in df.columns:
                return "Khong tim thay du lieu gia dong cua"
            
            df['close_clean'] = df['close'].apply(safe_float_conversion)
            df = df.dropna(subset=['close_clean'])
            
            if len(df) < window + 1:
                return f"Can it nhat {window + 1} diem du lieu de tinh RSI{window}"
            
            delta = df['close_clean'].diff()
            gain = delta.where(delta > 0, 0)
            loss = -delta.where(delta < 0, 0)
            
            avg_gain = gain.rolling(window=window, min_periods=1).mean()
            avg_loss = loss.rolling(window=window, min_periods=1).mean()
            
            rs = avg_gain / avg_loss.replace(0, np.nan)
            df['RSI'] = 100 - (100 / (1 + rs))
            
            df['RSI'] = df['RSI'].apply(lambda x: safe_float_conversion(min(max(x, 0), 100)) if pd.notna(x) else None)
            
            result_records = []
            for _, row in df.iterrows():
                record = {}
                for col in df.columns:
                    if col != 'close_clean':
                        record[col] = safe_float_conversion(row[col]) if isinstance(row[col], (int, float, np.number)) else clean_data_for_json(row[col])
                result_records.append(record)
            
            return result_records
        else:
            return data
    except Exception as e:
        logger.error(f"Loi tinh RSI: {e}")
        return f"Loi tinh RSI: {str(e)}"