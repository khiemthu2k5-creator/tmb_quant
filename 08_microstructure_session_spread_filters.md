# 08. Vi Cấu Trúc Thị Trường: Roll's Spread, Kyle's Lambda, Amihud Illiquidity & Phiên

## 1. Động lực học chi phí ẩn trong vi cấu trúc thị trường (Market Microstructure)
Khi giao dịch tần suất trung bình/cao trên `XAUUSD`, giả định khớp lệnh không ma sát là nguyên nhân chính khiến chiến lược dương trên giấy chuyển sang âm khi chạy thật. Hệ thống giám sát đồng thời 3 thước đo vi cấu trúc kinh điển:

### 1.1. Roll's Effective Spread Estimator ($s_{\text{eff}}$)
Trong mô hình Roll (1984), biến thiên giá giao dịch chịu ảnh hưởng bởi nảy giá giữa Bid và Ask ($P_t = m_t + c_{\text{roll}} q_t$ với $q_t \in \{-1, +1\}$). Tự hiệp phương sai bậc 1 của biến thiên giá $\Delta P_t$ mang dấu âm tỷ lệ với bình phương half-spread hiệu dụng:

$$s_{\text{eff}} = 2\sqrt{\max\big(0,\ -\text{Cov}(\Delta P_t, \Delta P_{t-1})\big)}$$

Khi $s_{\text{eff}}$ tăng vọt vượt xa spread niêm yết (`Ask - Bid`), sổ lệnh (order book) đang mỏng và giá có dấu hiệu giật hai chiều (quote stuffing / thin liquidity).

### 1.2. Kyle's Lambda ($\lambda_{\text{Kyle}}$ — Hệ số tác động giá)
Trong mô hình Kyle (1985), độ nhạy giá trước dòng lệnh có hướng (order flow toxicity) đo bằng hệ số hồi quy giữa biến thiên giá và khối lượng tick có dấu ($\text{TickVol}_t \cdot \text{sign}(C_t - O_t)$):

$$\Delta P_t = \lambda_{\text{Kyle}} \cdot \big(\text{TickVol}_t \cdot \text{sign}(\Delta P_t)\big) + \varepsilon_t$$

$\lambda_{\text{Kyle}}$ tăng cao cảnh báo thanh khoản đang rút khỏi thị trường; cùng một khối lượng tick nhỏ nhưng giá trượt đi rất xa.

### 1.3. Chỉ số kém thanh khoản Amihud ($\text{ILLIQ}_t$)

$$\text{ILLIQ}_t = \frac{1}{W} \sum_{i=t-W+1}^{t} \frac{|r_i|}{\text{TickVol}_i + \varepsilon}$$

Nếu $\text{ILLIQ}_t$ vượt bách phân vị thứ $95$ lịch sử, hệ thống khóa Engine B (DCA) để tránh rủi ro trượt giá dây chuyền khi cần đóng rổ khẩn cấp.

## 2. Lọc phiên, Rollover & Spread Trần (`bits 1, 2, 6`)
- **Cửa sổ phiên (`GATE_SESSION_ACTIVE` — bit 1):** Mặc định `13:00–23:00` UTC+7 (lưu ở offset `0x62..0x63` trong `.bin`), khóa cứng khung Rollover `03:45–05:15` (giờ VN) khi cường độ giãn spread đột biến.
- **Trần Spread động (`GATE_SPREAD_OK` — bit 2):**

$$\text{Spread}_{\text{now}} \le \min\left(\text{max\_spread\_points},\ \alpha_{\text{sp}} \cdot \frac{\text{ATR}_{14}}{\text{Point}}\right)$$

Với `max_spread_points = 35.0` (offset `0x5C`), $\alpha_{\text{sp}} = 0.08$ (Engine A) và $0.05$ (Engine B).
- **Cooldown bất đối xứng (`GATE_COOLDOWN_OK` — bit 6):** Nghỉ `cooldown_bars = 5` nến (byte `0x61`) sau thoát lệnh bình thường, và nhân $6\times$ (hoặc khóa hết phiên) nếu vừa kích hoạt `EXEC_KILL_SWITCH_TRIPPED`.
