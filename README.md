# Avellaneda-Stoikov HFT - Triển khai mô hình Market Making

Dự án này triển khai thuật toán Market Making (Tạo lập thị trường) dựa trên mô hình **Avellaneda-Stoikov**. Đây là một chiến thuật giao dịch tần suất cao (HFT) giúp tối ưu hóa việc đặt giá BID/ASK dựa trên mức độ rủi ro và lượng hàng tồn kho (inventory).

## 🚀 Các tính năng chính
- **Mô phỏng (Simulation)**: Chạy thử nghiệm mô hình với chuyển động Brown (Brownian motion) để kiểm tra hiệu quả của chiến thuật.
- **Kết nối Binance**: Tích hợp sẵn với sàn Binance (hỗ trợ cả Testnet) thông qua `binance-connector`.
- **Quản lý rủi ro**: Điều chỉnh tham số rủi ro ($\gamma$) và kiểm soát lượng hàng tồn kho tối đa.
- **Trực quan hóa**: Tự động vẽ biểu đồ kết quả sau khi mô phỏng (PnL, Inventory, Spread).

## 📂 Cấu trúc thư mục
- `src/main.py`: Script chạy mô phỏng thuật toán.
- `src/binance_bot.py`: Bot chạy thực tế trên sàn Binance.
- `src/strategy.py`: Logic cốt lõi của thuật toán Avellaneda-Stoikov.
- `config.yaml`: File cấu hình API và các tham số chiến thuật.
- `img/`: Chứa các biểu đồ mô phỏng kết quả.

## 🛠 Cài đặt

1. **Khởi tạo môi trường ảo Python:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/macOS
   # venv\Scripts\activate   # Windows
   ```

2. **Cài đặt các thư viện cần thiết:**
   ```bash
   pip install -r src/requirements.txt
   ```

## ⚙️ Cấu hình (config.yaml)
Chỉnh sửa file `config.yaml` để thiết lập thông số cho bot:
- `exchange`: API Key, Secret và cặp tiền giao dịch (ví dụ: `BTCUSDC`).
- `strategy`: Các tham số $\gamma$, $\sigma$, $k$, $T$ và giới hạn tồn kho.

## 💻 Cách sử dụng

### 1. Chạy mô phỏng (Simulation)
Để kiểm tra thuật toán hoạt động như thế nào trong môi trường giả lập:
```bash
python src/main.py
```
Sau khi chạy xong, các biểu đồ về PnL và phân phối lợi nhuận sẽ hiển thị.

### 2. Chạy Bot thực tế trên Binance
**Lưu ý:** Hãy thử nghiệm trên Testnet trước khi chạy thật.
```bash
python src/binance_bot.py
```

## 📊 Kết quả mô phỏng

Mô hình tính toán giá đặt lệnh (Reservation Price) dựa trên:
- **Giá hiện tại**: Mid-price của thị trường.
- **Inventory**: Nếu bạn đang giữ quá nhiều vị thế mua, giá sẽ được điều chỉnh giảm xuống để dễ khớp lệnh bán hơn và ngược lại.

![Simulation Results](img/simulation01.png "Kết quả mô phỏng")
*Hình 1: Diễn biến giá, PnL và lượng hàng tồn kho.*

![Pnl Histogram](img/pnl_distribution.png "Phân phối PnL")
*Hình 2: Phân phối lợi nhuận sau 1000 lần mô phỏng.*

## ⚠️ Lưu ý
- Giao dịch HFT yêu cầu độ trễ thấp và phí giao dịch cực thấp để có lãi.
- Mô hình này là bản triển khai cơ bản, cần tùy chỉnh thêm các tham số $\kappa$ và $\sigma$ theo thời gian thực để đạt hiệu quả tối ưu.
