# FINANCIAL-AGENT

Financial Agent là một ứng dụng phân tích tài chính và xử lý ngôn ngữ tự động cho thị trường chứng khoán Việt Nam.

## Cấu trúc dự án
```bash
FINANCIAL-AGENT/
├── models/ # Thư mục chứa các model
│ ├── pycache/
│ └── schemas.py # Định nghĩa schema dữ liệu
├── services/ # Dịch vụ xử lý chính
│ ├── pycache/
│ ├── data_service.py # Service xử lý dữ liệu
│ ├── nlp_processor.py # Xử lý ngôn ngữ tự nhiên
│ └── technical_indicators.py # Tính toán chỉ số kỹ thuật
├── tests/ # Thư mục kiểm thử
│ ├── test_auto.py # Kiểm thử tự động
│ └── test_vnstock_compare.py # So sánh với API vnstock
├── utils/ # Tiện ích hỗ trợ
│ ├── pycache/
│ ├── json_utils.py # Xử lý JSON
│ └── validators.py # Xác thực dữ liệu
├── AI Intern test questions.xlsx # Câu hỏi test cho AI 
├── main.py # File chính khởi chạy ứng dụng
├── requirements.txt # Danh sách thư viện cần thiết
└── README.md # Tài liệu dự án
```

## Tính năng chính

- **Xử lý dữ liệu tài chính**: Thu thập và xử lý dữ liệu thị trường chứng khoán
- **Phân tích NLP**: Xử lý ngôn ngữ tự nhiên cho văn bản tài chính
- **Chỉ số kỹ thuật**: Tính toán các chỉ số phân tích kỹ thuật
- **Kiểm thử tự động**: Hệ thống test cho các chức năng chính và kiểm tra xem Agent có trả về đúng hay không so với API của vnstock

## Cài đặt

1. Clone dự án:
```bash
git clone https://github.com/nguyenkhanhpro/FINANCIAL-AGENT.git
cd FINANCIAL-AGENT
```
2. Tạo môi trường ảo (khuyến nghị):
```bash
python -m venv env
source env/bin/activate  # Trên Windows: env\Scripts\activate
```
3. Cài đặt thư viện:
```python
pip install -U git+https://github.com/thinh-vu/vnstock.git@main
pip install -r requirements.txt
```
## Sử dụng
**Chạy ứng dụng chính:** 
```python
python main.py
```
**Truy cập vào trang `http://127.0.0.1:8000/docs`**
**POST /ask**
**Mục đích: Gửi câu hỏi phân tích tài chính**

- Mô tả: API chính để tương tác với AI agent, nhận câu hỏi và trả về phân tích chi tiết
- Input: Câu hỏi dạng text về cổ phiếu, thị trường, phân tích kỹ thuật
- Output: Phân tích AI chi tiết với dữ liệu và insights

**GET /test/{symbol}**
**Mục đích: Kiểm tra dữ liệu cho một mã chứng khoán cụ thể**
- Mô tả: Test connectivity và lấy thông tin cơ bản của mã chứng khoán
- Parameters:
    - symbol (path): Mã chứng khoáng (VD: VIC, VNM, FPT)
    - Output: Thông tin kiểm tra và dữ liệu mẫu

**GET /symbols**
**Mục đích: Lấy danh sách các mã chứng khoán hợp lệ**
- Mô tả: Trả về tất cả các mã cổ phiếu được hỗ trợ trong hệ thống
- Output: Danh sách mã chứng khoán có sẵn để phân tích

**GET /timeframes**
**Mục đích: Lấy các khung thời gian được hỗ trợ**

- Mô tả: Trả về các khung thời gian phân tích kỹ thuật (1D, 1W, 1M, v.v.)
- Output: Danh sách khung thời gian có sẵn

**GET /**
**Mục đích: Root endpoint - Kiểm tra trạng thái hệ thống**

- Mô tả: Health check và thông tin cơ bản về API
- Output: Thông tin server status và API version

## Kiểm thử
**Dự án bao gồm các test case:**
- `test_auto.py`: Kiểm thử tự động
- `test_vnstock_compare.py`: So sánh dữ liệu vnstock

**Chạy ứng dụng kiểm thử:**
```python
python tests/test_vnstock_compare.py
python tests/test_auto.py
```
## Cấu hình
**Cấu hình dự án có thể được điều chỉnh trong**
- `services/data_service.py`: Cấu hình dịch vụ dữ liệu
- `services/nlp_processor.py`: Cấu hình xử lý NLP
- `services/technical_indicators.py`: Cấu hình chỉ số kỹ thuật

## Ghi chú phát triển
- Sử dụng `schemas.py` để định nghĩa cấu trúc dữ liệu
- Các utility functions được đặt trong thư mục utils/
- Đảm bảo chạy test trước khi commit code