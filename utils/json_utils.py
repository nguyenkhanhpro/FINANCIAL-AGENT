import pandas as pd
import numpy as np
from datetime import datetime
import math
import json

class JSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (pd.Timestamp, datetime)):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            if math.isnan(obj) or math.isinf(obj):
                return None
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif hasattr(obj, 'to_dict'):
            return obj.to_dict()
        elif hasattr(obj, '__dict__'):
            return obj.__dict__
        return super().default(obj)

def safe_float_conversion(value):
    try:
        if value is None:
            return None
        if isinstance(value, (int, float)):
            if math.isnan(value) or math.isinf(value):
                return None
            return float(value)
        return float(value)
    except (ValueError, TypeError):
        return None

def clean_data_for_json(obj):
    if obj is None:
        return None
    elif isinstance(obj, (str, int, bool)):
        return obj
    elif isinstance(obj, float):
        return safe_float_conversion(obj)
    elif isinstance(obj, (pd.Timestamp, datetime)):
        return obj.strftime('%Y-%m-%d %H:%M:%S')
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return safe_float_conversion(obj)
    elif isinstance(obj, np.ndarray):
        return [safe_float_conversion(x) for x in obj.tolist()]
    elif isinstance(obj, dict):
        return {k: clean_data_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_data_for_json(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(clean_data_for_json(item) for item in obj)
    elif hasattr(obj, 'to_dict'):
        try:
            return clean_data_for_json(obj.to_dict())
        except:
            return str(obj)
    elif hasattr(obj, '__dict__'):
        return clean_data_for_json(obj.__dict__)
    else:
        try:
            return str(obj)
        except:
            return None