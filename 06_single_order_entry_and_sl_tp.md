# 06. Engine A: Bài Toán Dừng Tối Ưu, Range-Based Volatility & Định Cỡ SL/TP

## 1. Công thức hóa điểm vào lệnh như bài toán Impulse Control
Engine A tìm kiếm cấu hình có **tỷ số SNR lớn và độ lệch hồi pha thuận lợi**:
- Trạng thái xu hướng xác thực qua thanh ghi: `bits 0..7 == 0xFF`, `REGIME_TREND_PERSISTENT == 1` ($\hat{H} > 0.55,\ VR(q) > 1.05,\ P(\text{Trend}) > 0.70$), và đồng thuận khung lớn `REGIME_HTF_BULL` (hoặc `BEAR`).
- Chỉ số động lượng Kalman đạt ngưỡng có ý nghĩa thống kê ($|\tilde{v}_t| > 0.50$, tương đương tỷ lệ xác nhận xu hướng $\text{SNR}_t > 0.25$).
- Giá vừa trải qua nhịp nén hồi kỹ thuật ($z_{\text{inn}, t} = e_t / \sqrt{S_t} \in [-1.5, -0.25]$ với Long) và xuất hiện **xung tăng tốc trở lại** ($z_{\text{inn}, t} > z_{\text{inn}, t-1}$ kèm phá đỉnh nến liền trước $P_t > \text{High}_{t-1}$).

## 2. Ước lượng biến động hiệu quả bằng Garman–Klass Range Estimator
Thay vì chỉ dùng ATR (chỉ lấy $\text{True Range}$ dạng max đơn giản), kết hợp thêm bộ ước lượng phương sai sử dụng cả **OHLC** của **Garman–Klass** (hiệu quả thống kê gấp $\sim 7.4\times$ so với phương sai đóng-cửa thuần túy):

$$\hat{\sigma}_{\text{GK}, t}^2 = \frac{1}{2}\left[\ln\left(\frac{H_t}{L_t}\right)\right]^2 - (2\ln 2 - 1)\left[\ln\left(\frac{C_t}{O_t}\right)\right]^2$$

Độ lệch chuẩn giá tức thời quy đổi theo mức giá hiện tại $P_t$:

$$\hat{\sigma}_{\text{price}, t} = P_t \cdot \sqrt{\text{EMA}_{14}(\hat{\sigma}_{\text{GK}, t}^2)}$$

## 3. Khoảng cách Stop Loss đa tiêu chuẩn & Chặn trên biến động
Khoảng cách cắt lỗ $\Delta_{\text{SL}}$ phải vượt qua vùng nhiễu cấu trúc địa phương lẫn độ bất định dự báo Kalman:

$$\Delta_{\text{SL}} = \max\Big(\text{minSL},\ \text{StructDist}_L + 0.6 \cdot \text{ATR}_{14},\ 2.0 \cdot \sqrt{S_t},\ 1.8 \cdot \hat{\sigma}_{\text{price}, t}\Big)$$

Với $\text{StructDist}_{L, \text{long}} = P_{\text{entry}} - \min_{i \in [t-L, t]} \text{Low}_i$ ($L = 8$).
- **Điều kiện từ chối (Tail Volatility Rejection):** Nếu $\Delta_{\text{SL}} > \text{maxSL}$ (hoặc $\Delta_{\text{SL}} > 3.5 \cdot \hat{\sigma}_{\text{price}, t}$), xác suất nến vừa trải qua cú nhảy Lévy rất cao $\implies$ **hủy tín hiệu** để không mua đỉnh/bán đáy.
- **Take Profit mục tiêu:** $\Delta_{\text{TP}} = \Delta_{\text{SL}} \cdot \text{RR}_{\text{target}}$, mặc định $\text{RR}_{\text{target}} = 3.0$ (offset `0x34` trong `.bin`).

## 4. Điều kiện bất biến thực thi nguyên tử (Atomic Execution Invariant)
- Mọi lệnh của Engine A bắt buộc đính kèm `SL` và `TP` trong cùng một gói RPC `OrderSend()` gửi lên máy chủ MT5.
- Kiểm tra ràng buộc sàn giao dịch:

$$\Delta_{\text{SL}} > \text{SYMBOL\_TRADE\_STOPS\_LEVEL} \cdot \text{Point} + \text{Spread}_{\text{now}}$$
