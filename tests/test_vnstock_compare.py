from vnstock import Quote, Company
import requests

def quick_test_all():
    """Test nhanh tat ca chuc nang"""
    
    test_cases = [
        ("FPT", "Lay gia co phieu FPT 1 thang gan nhat", "quote"),
        ("VCB", "Thong tin cong ty VCB", "company"),
        ("VIC", "Co dong lon cua VIC", "shareholders"),
        ("HPG", "Ban lanh dao cua HPG", "officers"),
        ("VNM", "Cong ty con cua VNM", "subsidiaries"),
        ("FPT", "Tinh SMA9 cua FPT 2 tuan", "technical"),
    ]
    
    for symbol, question, test_type in test_cases:
        print(f"\n{'='*50}")
        print(f"TEST: {symbol} - {question}")
        print('='*50)
        
        try:
            if test_type == "quote":
                quote = Quote(symbol=symbol, source="TCBS")
                df = quote.history(start="2024-10-01", end="2024-11-13", interval="1D", to_df=True)
                if df is not None:
                    print(f"VNStock Quote: {len(df)} ban ghi")
                    print("5 dong cuoi:")
                    print(df.tail().to_string())
                
            elif test_type == "company":
                company = Company(symbol=symbol, source="TCBS")
                info = company.overview()
                if info is not None:
                    print("VNStock Company Overview:")
                    if hasattr(info, 'to_dict'):
                        print(info.to_dict())
                    else:
                        print(info)
                        
            elif test_type == "shareholders":
                # Test shareholders
                company = Company(symbol=symbol, source="TCBS")
                shareholders = company.shareholders()
                if shareholders is not None:
                    print(f"VNStock Shareholders: {len(shareholders) if hasattr(shareholders, '__len__') else 'N/A'} ban ghi")
                    
            elif test_type == "officers":
                # Test officers
                company = Company(symbol=symbol, source="TCBS")
                officers = company.officers(filter_by='working')
                if officers is not None:
                    print(f"VNStock Officers: {len(officers) if hasattr(officers, '__len__') else 'N/A'} ban ghi")
                    
            elif test_type == "subsidiaries":
                # Test subsidiaries
                company = Company(symbol=symbol, source="TCBS")
                subsidiaries = company.subsidiaries(filter_by='all')
                if subsidiaries is not None:
                    print(f"VNStock Subsidiaries: {len(subsidiaries) if hasattr(subsidiaries, '__len__') else 'N/A'} ban ghi")
            
            # Goi Agent API
            agent_url = "http://127.0.0.1:8000/ask"
            payload = {"question": question}
            resp = requests.post(agent_url, json=payload)
            api_response = resp.json()
            
            print(f"Agent API Response: {len(api_response.get('answer', [])) if isinstance(api_response.get('answer'), list) else 'N/A'} ban ghi")
            
        except Exception as e:
            print(f"Loi: {str(e)}")

if __name__ == "__main__":
    quick_test_all()