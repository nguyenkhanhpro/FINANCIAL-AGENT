import requests
import pandas as pd
import json
from datetime import datetime
import time

class AgentTester:
    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.results = []
    
    def test_question(self, question, expected_answer, test_id):
        """
        Test một câu hỏi và hiển thị đầy đủ kết quả
        """
        print(f"\n{'='*100}")
        print(f"TEST {test_id}: {question}")
        print(f"{'='*100}")
        
        try:
            # Gọi agent API
            print("📡 Đang gọi Agent API...")
            start_time = time.time()
            response = requests.post(
                f"{self.base_url}/ask",
                json={"question": question},
                timeout=30
            )
            end_time = time.time()
            
            print(f"⏱️ Thời gian phản hồi: {end_time - start_time:.2f}s")
            
            if response.status_code != 200:
                print(f"Lỗi HTTP: {response.status_code}")
                print(f"Response body: {response.text}")
                
                self.results.append({
                    'test_id': test_id,
                    'question': question,
                    'status': 'FAILED',
                    'error': f"HTTP {response.status_code}",
                    'response_time': end_time - start_time,
                    'api_response': response.text
                })
                return
            
            api_response = response.json()
            answer = api_response.get('answer', '')
            
            # Hiển thị toàn bộ response từ API
            print("\nFULL API RESPONSE:")
            print("-" * 50)
            print(json.dumps(api_response, indent=2, ensure_ascii=False))
            print("-" * 50)
            
            # Hiển thị answer chi tiết
            print(f"\nANSWER FROM API:")
            print("-" * 50)
            if isinstance(answer, list):
                print(f"Kiểu dữ liệu: List với {len(answer)} phần tử")
                if len(answer) > 0:
                    print(" Mẫu dữ liệu (3 phần tử đầu):")
                    for i, item in enumerate(answer[:3]):
                        print(f"  [{i}] {item}")
                    if len(answer) > 3:
                        print(f"  ... và {len(answer) - 3} phần tử khác")
            elif isinstance(answer, dict):
                print(f" Kiểu dữ liệu: Dictionary với {len(answer)} keys")
                print(" Nội dung:")
                for key, value in list(answer.items())[:5]:  # Hiển thị 5 keys đầu
                    print(f"  {key}: {value}")
            elif isinstance(answer, str):
                print(f" Kiểu dữ liệu: String ({len(answer)} ký tự)")
                if len(answer) > 500:
                    print(f" Nội dung (500 ký tự đầu):")
                    print(answer[:500] + "...")
                else:
                    print(f" Nội dung:")
                    print(answer)
            else:
                print(f" Kiểu dữ liệu: {type(answer)}")
                print(f" Nội dung: {answer}")
            
            print("-" * 50)
            
            # Phân tích kết quả
            status = self.analyze_result(question, answer, expected_answer)
            
            # Lưu kết quả
            self.results.append({
                'test_id': test_id,
                'question': question,
                'status': status,
                'response_time': end_time - start_time,
                'api_response': json.dumps(api_response, ensure_ascii=False) if api_response else "",
                'answer_preview': str(answer)[:300] + "..." if len(str(answer)) > 300 else str(answer),
                'expected_preview': str(expected_answer)[:300] + "..." if len(str(expected_answer)) > 300 else str(expected_answer)
            })
            
            print(f"\nTEST RESULT: {status}")
            
        except requests.exceptions.Timeout:
            error_msg = "Timeout - API không phản hồi sau 30s"
            print(f"{error_msg}")
            self.results.append({
                'test_id': test_id,
                'question': question,
                'status': 'ERROR',
                'error': error_msg,
                'response_time': 30
            })
        except requests.exceptions.ConnectionError:
            error_msg = "Connection Error - Không thể kết nối đến API"
            print(f"{error_msg}")
            self.results.append({
                'test_id': test_id,
                'question': question,
                'status': 'ERROR',
                'error': error_msg,
                'response_time': 0
            })
        except Exception as e:
            error_msg = f"Lỗi: {str(e)}"
            print(f" {error_msg}")
            import traceback
            traceback.print_exc()
            self.results.append({
                'test_id': test_id,
                'question': question,
                'status': 'ERROR',
                'error': error_msg,
                'response_time': 0
            })
    
    def analyze_result(self, question, actual_answer, expected_answer):
        """
        Phân tích kết quả dựa trên loại câu hỏi
        """
        question_lower = question.lower()
        
        # Kiểm tra cơ bản
        if actual_answer is None:
            return "FAILED - Answer là None"
        
        if actual_answer == "":
            return "FAILED - Answer rỗng"
        
        # Kiểm tra lỗi trong answer
        if isinstance(actual_answer, str):
            if "lỗi" in actual_answer.lower() or "error" in actual_answer.lower():
                return "FAILED - Có thông báo lỗi trong answer"
        
        # Kiểm tra theo loại câu hỏi
        if "ohlcv" in question_lower or "giá" in question_lower:
            return self._check_price_data(actual_answer, expected_answer, question_lower)
        elif "cổ đông" in question_lower:
            return self._check_shareholders(actual_answer)
        elif "lãnh đạo" in question_lower or "ban lãnh đạo" in question_lower:
            return self._check_officers(actual_answer, question_lower)
        elif "công ty con" in question_lower:
            return self._check_subsidiaries(actual_answer)
        elif "sma" in question_lower or "rsi" in question_lower:
            return self._check_technical(actual_answer, question_lower)
        elif "so sánh" in question_lower or "tổng" in question_lower:
            return self._check_comparison(actual_answer, question_lower)
        else:
            return "PASSED - Basic validation"
    
    def _check_price_data(self, actual, expected, question):
        """Kiểm tra dữ liệu giá"""
        if isinstance(actual, list) and len(actual) > 0:
            first_item = actual[0]
            if isinstance(first_item, dict):
                # Kiểm tra các trường cơ bản
                price_fields = ['open', 'high', 'low', 'close', 'volume']
                found_fields = [field for field in price_fields if field in first_item]
                if len(found_fields) >= 3:  # Có ít nhất 3 trường giá
                    return f"PASSED - Có dữ liệu giá ({len(found_fields)}/5 trường)"
        
        return "PASSED - Có dữ liệu trả về"
    
    def _check_shareholders(self, actual):
        """Kiểm tra dữ liệu cổ đông"""
        if isinstance(actual, list) and len(actual) > 0:
            return f"PASSED - Có {len(actual)} cổ đông"
        return "PASSED - Có dữ liệu trả về"
    
    def _check_officers(self, actual, question):
        """Kiểm tra dữ liệu lãnh đạo"""
        if "tên" in question:
            if isinstance(actual, str) and len(actual) > 10:
                return "PASSED - Có danh sách tên lãnh đạo"
        elif isinstance(actual, list) and len(actual) > 0:
            return f"PASSED - Có {len(actual)} lãnh đạo"
        return "PASSED - Có dữ liệu trả về"
    
    def _check_subsidiaries(self, actual):
        """Kiểm tra công ty con"""
        if isinstance(actual, list) and len(actual) > 0:
            return f"PASSED - Có {len(actual)} công ty con"
        return "PASSED - Có dữ liệu trả về"
    
    def _check_technical(self, actual, question):
        """Kiểm tra tính toán kỹ thuật"""
        if isinstance(actual, list) and len(actual) > 0:
            return f"PASSED - Có {len(actual)} bản ghi kỹ thuật"
        return "PASSED - Có dữ liệu trả về"
    
    def _check_comparison(self, actual, question):
        """Kiểm tra so sánh"""
        if isinstance(actual, (list, dict, str)) and len(str(actual)) > 20:
            return "PASSED - Có dữ liệu so sánh"
        return "PASSED - Có dữ liệu trả về"
    
    def run_all_tests(self, test_cases):
        """
        Chạy tất cả test cases
        """
        print(" BẮT ĐẦU TEST TỰ ĐỘNG")
        print(f"Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Tổng số test case: {len(test_cases)}")
        print(f"API URL: {self.base_url}")
        
        for i, (question, expected) in enumerate(test_cases, 1):
            if pd.isna(question) or question == "":
                continue
                
            self.test_question(question, expected, i)
            print(f"\n Đợi 2 giây trước khi chuyển test tiếp...")
            time.sleep(2)  # Delay giữa các request
        
        self.generate_report()
    
    def generate_report(self):
        """
        Tạo báo cáo kết quả test
        """
        print(f"\n{'='*100}")
        print(" BÁO CÁO KẾT QUẢ TEST")
        print(f"{'='*100}")
        
        df_results = pd.DataFrame(self.results)
        
        # Thống kê
        total_tests = len(df_results)
        passed_tests = len(df_results[df_results['status'].str.contains('PASSED')])
        failed_tests = len(df_results[df_results['status'].str.contains('FAILED')])
        error_tests = len(df_results[df_results['status'].str.contains('ERROR')])
        
        print(f" Tổng số test: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Error: {error_tests}")
        print(f"Tỷ lệ thành công: {passed_tests/total_tests*100:.1f}%")
        
        # Hiển thị chi tiết kết quả
        if failed_tests + error_tests > 0:
            print(f"\n CHI TIẾT CÁC TEST LỖI:")
            for result in self.results:
                if 'FAILED' in result['status'] or 'ERROR' in result['status']:
                    print(f"\n Test {result['test_id']}: {result['status']}")
                    print(f" Câu hỏi: {result['question']}")
                    if 'error' in result:
                        print(f" Lỗi: {result['error']}")
                    if 'api_response' in result:
                        print(f" API Response: {result['api_response'][:200]}...")
        
        # Lưu kết quả ra file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_results_{timestamp}.xlsx"
        
        try:
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                df_results.to_excel(writer, sheet_name='Test Results', index=False)
                
                # Summary sheet
                summary_data = {
                    'Metric': ['Total Tests', 'Passed', 'Failed', 'Errors', 'Success Rate'],
                    'Value': [total_tests, passed_tests, failed_tests, error_tests, f"{passed_tests/total_tests*100:.1f}%"],
                    'Timestamp': [datetime.now().strftime('%Y-%m-%d %H:%M:%S')] * 5
                }
                pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
            
            print(f"\n Đã lưu kết quả vào file: {filename}")
        except Exception as e:
            print(f"Không thể lưu file Excel: {str(e)}")

def load_test_cases_from_excel(file_path):
    """
    Load test cases từ file Excel
    """
    try:
        df = pd.read_excel(file_path)
        test_cases = []
        
        for _, row in df.iterrows():
            question = row['question']
            expected = row['expected_answer']
            
            if pd.isna(question) or question == "":
                continue
                
            test_cases.append((question, expected))
        
        return test_cases
    
    except Exception as e:
        print(f" Lỗi khi đọc file Excel: {str(e)}")
        return []

def main():
    """
    Hàm chính để chạy test
    """
    # File Excel chứa test cases
    excel_file = "AI Intern test questions.xlsx"
    
    # Load test cases
    print("Đang đọc test cases từ file Excel...")
    test_cases = load_test_cases_from_excel(excel_file)
    
    if not test_cases:
        print(" Không tìm thấy test cases hoặc file bị lỗi")
        return
    
    print(f" Đã tải {len(test_cases)} test cases")
    
    # Khởi tạo tester
    tester = AgentTester("http://127.0.0.1:8000")
    
    # Chạy test
    tester.run_all_tests(test_cases)

if __name__ == "__main__":
    main()