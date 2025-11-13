VALID_SYMBOLS = {
    'VCB', 'VPB', 'BID', 'CTG', 'MBB', 'TCB', 'ACB', 'HDB', 'STB', 'EIB', 
    'FPT', 'VIC', 'VHM', 'VRE', 'VNM', 'MSN', 'HPG', 'HSG', 'NKG', 'SMC',
    'GAS', 'PLX', 'POW', 'GVR', 'BSR', 'OIL', 'PVD', 'PVC',
    'SSI', 'HCM', 'VND', 'VCI', 'CTS', 'FTS', 'APS', 'VIX',
    'DIG', 'KDC', 'MWG', 'FRT', 'PNJ', 'MSN', 'VJC', 'HVN',
    'REE', 'SAM', 'DRC', 'DGW', 'DHC', 'DPR', 'DPM'
}

SUPPORTED_TIMEFRAMES = {
    '1d': '1D', '1day': '1D', 'daily': '1D', 'ngay': '1D', 'd': '1D',
    '1h': '1H', '1hour': '1H', 'hourly': '1H', 'gio': '1H', 'h': '1H',
    '4h': '4H', '4hour': '4H', '4gio': '4H',
    '1m': '1', '1min': '1', '1minute': '1', '1phut': '1', 'phut': '1', 'm': '1',
    '5m': '5', '5min': '5', '5phut': '5',
    '15m': '15', '15min': '15', '15phut': '15',
    '30m': '30', '30min': '30', '30phut': '30',
    '1w': '1W', '1week': '1W', 'weekly': '1W', 'tuan': '1W', 'w': '1W',
    '1month': '1M', 'monthly': '1M', 'thang': '1M', '1mth': '1M'
}

def validate_symbol(symbol):
    symbol = symbol.upper().strip()
    if symbol in VALID_SYMBOLS:
        return symbol
    return None