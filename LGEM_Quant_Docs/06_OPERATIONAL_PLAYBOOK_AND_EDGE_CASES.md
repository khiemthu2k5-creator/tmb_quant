# 06. Operational Playbook, Worked Example & Failure Modes

Tài liệu thực chiến giúp bạn (và cộng đồng của bạn) áp dụng **LGEM v2.0** vào biểu đồ hàng ngày mà không bị ngợp bởi toán học.

---

## 1. Ví dụ số thực tế từng bước (Worked Example: `XAUUSD / Gold`)

Giả sử tài khoản của bạn là **`$10,000`**, mức rủi ro chuẩn **`0.5%` (`$50`/lệnh)**.

1. **Bước 1 (HTF Mapping - `1H`):** Trước phiên NY AM (`08:30 EST`), bạn đánh dấu đỉnh phiên Á (`Asia High`) nằm tại **`2650.00`** và đáy phiên Á (`Asia Low`) nằm tại **`2632.00`**.
2. **Bước 2 (The Sweep - `5m` lúc `09:55 EST` Macro Window):**
   - Giá bất ngờ phóng vọt lên **`2652.40`** (quét sạch Stop-Loss trên `2650.00`), nhưng ngay sau đó rút râu dài và đóng nến 5m tại **`2649.10`**.
   - Kiểm tra nhanh: Nến mở tại `2649.50`, đóng `2649.10` $\rightarrow$ Thân nến `0.40`, Râu trên `2.90` $\rightarrow$ `WBR = 2.90 / 0.40 = 7.25` ($\ge 1.5$, quá đẹp!).
3. **Bước 3 (Displacement & MSS - `1m / 5m`):**
   - Nến tiếp theo xả mạnh một cây thân đặc dài xuống **`2644.00`**, đóng cửa phá vỡ đáy gần nhất (`2646.50` $\rightarrow$ **MSS Confirmed**), đồng thời để lại khoảng trống **Bearish FVG** từ **`2646.80` đến `2648.80`** (nằm hoàn toàn trên mức 50% Equilibrium `2648.20`? Không: `50%` của `2652.40 -> 2644.00` là `2648.20`, như vậy nửa trên của FVG từ `2648.20 - 2648.80` nằm trong vùng **Premium**).
4. **Bước 4 (Precision Limit Entry & Sizing):**
   - Đặt **Sell Limit** tại **`2648.30`** (vùng Premium trong FVG).
   - Đặt **Stop-Loss** sau râu quét (`2652.40 + 0.30 buffer`) = **`2652.70`** $\rightarrow$ Khoảng cách rủi ro = **`4.40` giá**.
   - Khối lượng lệnh (Position Size):
     $$\text{Size} = \frac{\$10{,}000 \times 0.005}{4.40 \times 100 \text{ oz/lot}} = \frac{\$50}{440} \approx \mathbf{0.11 \text{ lots}}$$
   - Đặt **TP1 (`+2.0R`)** tại **`2639.50`** (chốt `0.06 lots`), **TP2 (`Asia Low`)** tại **`2632.00`** (R:R đạt **`3.70R`**, chốt `0.03 lots`), giữ `0.02 lots` gồng runner.
   - Khi giá chạm **`2641.70`** (`+1.5R`), lập tức dời SL về **`2648.30`** (Hòa vốn).

---

## 2. Sáu bẫy tử thần cần tránh (6 Failure Modes & Edge Cases)

| STT | Loại bẫy (Failure Mode) | Dấu hiệu nhận biết | Cách xử lý bắt buộc |
| :---: | :--- | :--- | :--- |
| **1** | **High-Impact News Spike** | Trước/sau tin đỏ `CPI`, `NFP`, `FOMC`, `Rate Decision` `+/- 15 phút`. | **Đóng băng giao dịch.** Tin ra làm giãn spread và quét SL 2 đầu vô nghĩa. |
| **2** | **Inducement Trap (Quét lần 2)** | Giá phá một đỉnh/đáy phụ quá nông ngay sát vùng LP mà chưa có Displacement mạnh. | Chờ phá **True Structural Pivot** kèm `Z_body >= 1.5` mới tính là MSS. |
| **3** | **Trend-Day Steamroller** | Giá bám sát `EMA 9` hoặc dải ngoài Bollinger Band, các cây nến kéo dài cùng màu liên tục (`Hurst > 0.65`). | **Cấm bắt đỉnh/đáy ngược xu hướng** ở khung nhỏ; chỉ trade theo chiều xu hướng chính hoặc đợi LP khung `4H/Daily`. |
| **4** | **Runaway Train (Lỡ tàu)** | Giá chạm `75%` đường tới TP trước khi quay lại khớp lệnh Limit tại FVG. | **Hủy lệnh Limit ngay lập tức.** FVG bị bỏ lại sau khi đạt mục tiêu không còn giá trị bảo vệ. |
| **5** | **Low-Liquidity Asian Chop** | Phiên Á biên độ hẹp (`ATR_pct < 15%`), râu nến lộn xộn. | Chỉ dùng phiên Á để vẽ hộp đánh dấu thanh khoản cho London/NY quét. |
| **6** | **Correlated Double-Exposure** | Vào lệnh cả `EURUSD` lẫn `GBPUSD` (hoặc `BTC` & `ETH`) cùng lúc với full risk. | Chỉ chọn **1 cặp đẹp nhất** (hoặc cặp có SMT Divergence mạnh hơn), hoặc chia đôi rủi ro mỗi cặp `0.5R`. |

---

## 3. Pre-Trade Checklist (In ra dán cạnh màn hình)

- [ ] **Time Gate:** Đang ở trong phiên `London Open (02:00-05:00 EST)` hoặc `NY AM (08:30-11:00 EST)`?
- [ ] **News Gate:** Không có tin tức đỏ trong vòng `+/- 15 phút`?
- [ ] **Step 1 (HTF LP):** Giá vừa chạm vào vùng thanh khoản rõ ràng (`PDH/PDL`, `Asia H/L`, `EQH/EQL`)?
- [ ] **Step 2 (Liq Grab):** Nến đã rút râu quay đầu đóng cửa trong biên độ (`WBR >= 1.5`), không phải đóng thân đặc phá vỡ thật?
- [ ] **Step 3 (MSS + FVG):** Đã có nhịp đẩy mạnh (`Z-Score >= 1.5`) phá cấu trúc thật và để lại `FVG` nằm đúng vùng `Premium` (Sell) / `Discount` (Buy)?
- [ ] **Step 4 (Risk & R:R):** R:R về vùng thanh khoản đối diện $\ge 1:2.5$ và đã tính đúng Lot Size theo công thức cố định?
- [ ] **Circuit Breaker:** Tổng lỗ trong ngày chưa chạm `-2.0%`?
