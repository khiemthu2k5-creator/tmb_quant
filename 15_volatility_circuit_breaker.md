# 15. Ngắt Mạch Biến Động: BNS Bipower Variation Jump Test & CUSUM Change-Point

## 1. Tách thành phần Khuếch tán liên tục và Cú nhảy Lévy (Barndorff-Nielsen–Shephard)
Để phân biệt giữa biến động bình thường (nhiều nến liên tiếp) và cú sốc nhảy giá gián đoạn (Lévy jump do tin kinh tế / thanh khoản rỗng), hệ thống dùng bộ ước lượng **Realized Variance ($RV$)** và **Realized Bipower Variation ($BV$)** trên cửa sổ $W$ nến nội nhật:

$$RV_t = \sum_{i=t-W+1}^{t} r_i^2, \qquad BV_t = \frac{\pi}{2}\sum_{i=t-W+2}^{t} |r_i|\,|r_{i-1}|$$

Theo định lý hội tụ của Barndorff-Nielsen & Shephard (2004), khi tần suất lấy mẫu tăng lên, $BV_t$ miễn nhiễm với thành phần nhảy và chỉ hội tụ về **phương sai tích hợp liên tục** $\int \sigma_s^2\,ds$, trong khi hiệu số đo trực tiếp đóng góp của các cú nhảy:

$$\hat{J}_t = \max\left(0,\ \frac{RV_t - BV_t}{RV_t}\right)$$

Khi $\hat{J}_t > 0.35$ (trên $35\%$ tổng phương sai đến từ nhảy giá rời rạc) hoặc $|r_t| > 4\sigma_{\text{EWMA}}$, bit `GATE_VOL_NORMAL` (bit `3`) lập tức hạ về `0`.

## 2. Phát hiện điểm đổi chế độ nhanh bằng Thuật toán Page–Hinkley / CUSUM
Để phản ứng nhanh hơn cửa sổ trượt dài của Hurst Exponent khi biến động bùng phát đột ngột, sử dụng thống kê **CUSUM một phía** trên biên độ chuẩn hóa $z_{\text{abs}, t} = |r_t| / \sigma_{\text{EWMA}, t-1}$:

$$S_t^+ = \max\Big(0,\ S_{t-1}^+ + z_{\text{abs}, t} - k_{\text{ref}}\Big)$$

Với $k_{\text{ref}} = 1.25$. Ngay khi $S_t^+ > h_{\text{cusum}}$ (ví dụ $h_{\text{cusum}} = 5.0$), hệ thống xác nhận đã có chuyển dịch cấu trúc phương sai (Variance Change-Point) và kích hoạt khóa phòng thủ.

## 3. Tích hợp MT5 Economic Calendar & Hysteresis Schmitt Trigger
- **Cửa sổ tin đỏ (`GATE_NEWS_CLEAR` — bit 7):** Truy vấn `CalendarValueHistory()` trước và sau tin `CALENDAR_IMPORTANCE_HIGH` $30$ phút cho `USD/EUR/GBP`.
- **Schmitt Trigger chống rung (Hysteresis):**
  - Ngắt mạch khi $\rho_{\text{vol}} = \text{ATR}_3 / \text{ATR}_{50} > 2.5$ hoặc $\hat{J}_t > 0.35$.
  - Chỉ cho phép mở lại khi $\rho_{\text{vol}} < 1.6$ và $S_t^+ < 1.5$ duy trì liên tục $3$ nến đóng cửa kèm `GATE_SPREAD_OK == 1`.
