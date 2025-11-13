from fastapi import FastAPI
from fastapi.responses import JSONResponse
from models.schemas import QuestionRequest
from services.data_service import safe_company_call, safe_price_call
from services.nlp_processor import parse_intent, extract_symbol, extract_date_range, extract_limit, extract_window_size, extract_timeframe
from services.technical_indicators import calculate_sma, calculate_rsi
from utils.json_utils import clean_data_for_json
from utils.validators import validate_symbol, VALID_SYMBOLS, SUPPORTED_TIMEFRAMES
import logging

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = FastAPI(title="Vietnam Stock Agent")

@app.post("/ask")
async def ask(req: QuestionRequest):
    try:
        logger.info(f"=== NEW QUESTION: {req.question} ===")
        
        question = req.question
        intent = parse_intent(question)
        symbol = extract_symbol(question)
        start, end = extract_date_range(question)
        limit = extract_limit(question)
        window = extract_window_size(question)
        timeframe = extract_timeframe(question)

        logger.info(f"Parsed: intent={intent}, symbol={symbol}, dates={start}-{end}, limit={limit}, window={window}, timeframe={timeframe}")

        if not symbol:
            response_data = {
                "answer": "Khong tim thay ma chung khoan hop le. Vui long thu voi cac ma nhu: VCB, FPT, VIC, HPG, VNM...",
                "suggestions": ["VCB - Ngan hang Ngoai thuong", "FPT - Tap doan FPT", "VIC - Vingroup", "HPG - Hoa Phat", "VNM - Vinamilk"]
            }
            return JSONResponse(content=clean_data_for_json(response_data))

        # Xu ly theo intent
        result = None
        if intent == "company_info":
            result = safe_company_call(symbol, 'overview')
        elif intent == "shareholders":
            result = safe_company_call(symbol, 'shareholders')
        elif intent == "officers":
            result = safe_company_call(symbol, 'officers')
        elif intent == "subsidiaries":
            result = safe_company_call(symbol, 'subsidiaries')
        elif intent == "price":
            result = safe_price_call(symbol, start, end, limit, timeframe)
        elif intent == "sma":
            price_data = safe_price_call(symbol, start, end, limit, timeframe)
            result = calculate_sma(price_data, window)
        elif intent == "rsi":
            price_data = safe_price_call(symbol, start, end, limit, timeframe)
            result = calculate_rsi(price_data, window)
        else:
            result = safe_price_call(symbol, start, end, limit, timeframe)

        response_data = {
            "question": question,
            "symbol": symbol,
            "intent": intent,
            "date_range": f"{start} to {end}",
            "timeframe": timeframe,
            "window_size": window if intent in ["sma", "rsi"] else None,
            "answer": result
        }

        # Lam sach toan bo response truoc khi tra ve
        cleaned_response = clean_data_for_json(response_data)
        return JSONResponse(content=cleaned_response)

    except Exception as e:
        logger.error(f"Unexpected error in /ask: {str(e)}")
        import traceback
        traceback.print_exc()
        error_response = {
            "answer": f"Loi he thong: {str(e)}",
            "suggestion": "Vui long thu lai voi ma chung khoan khac nhu VCB, FPT, VIC..."
        }
        return JSONResponse(content=clean_data_for_json(error_response), status_code=500)

@app.get("/test/{symbol}")
async def test_symbol(symbol: str, function: str = "price"):
    valid_symbol = validate_symbol(symbol)
    if not valid_symbol:
        return JSONResponse(content={"error": f"Ma {symbol} khong hop le", "valid_symbols": list(VALID_SYMBOLS)})
    
    try:
        if function == "price":
            result = safe_price_call(valid_symbol)
        elif function == "company_info":
            result = safe_company_call(valid_symbol, 'overview')
        elif function == "officers":
            result = safe_company_call(valid_symbol, 'officers')
        elif function == "shareholders":
            result = safe_company_call(valid_symbol, 'shareholders')
        elif function == "subsidiaries":
            result = safe_company_call(valid_symbol, 'subsidiaries')
        else:
            return JSONResponse(content={"error": f"Function {function} khong duoc ho tro"})
            
        response_data = {
            "symbol": valid_symbol,
            "function": function,
            "result": result,
            "success": not isinstance(result, str) or "loi" not in result.lower()
        }
        
        return JSONResponse(content=clean_data_for_json(response_data))
    except Exception as e:
        return JSONResponse(content={"error": str(e)})

@app.get("/symbols")
async def get_valid_symbols():
    return JSONResponse(content={
        "valid_symbols": sorted(list(VALID_SYMBOLS)),
        "count": len(VALID_SYMBOLS)
    })

@app.get("/timeframes")
async def get_supported_timeframes():
    return JSONResponse(content={
        "supported_timeframes": SUPPORTED_TIMEFRAMES,
        "default": "1D"
    })

@app.get("/")
async def root():
    return JSONResponse(content={
        "message": "Vietnam Stock Agent API - Stable Version",
        "endpoints": {
            "ask": "POST /ask - Hoi thong tin chung khoan",
            "test": "GET /test/{symbol} - Test symbol cu the", 
            "symbols": "GET /symbols - Danh sach ma hop le",
            "timeframes": "GET /timeframes - Danh sach timeframe ho tro"
        },
        "examples": [
            "POST /ask - {'question': 'SMA9 cua VIC 2 tuan 1D'}",
            "POST /ask - {'question': 'Gia co phieu FPT 10 ngay'}",
            "POST /ask - {'question': 'Ban lanh dao VCB'}",
            "GET /test/VCB?function=officers",
            "GET /symbols"
        ]
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")