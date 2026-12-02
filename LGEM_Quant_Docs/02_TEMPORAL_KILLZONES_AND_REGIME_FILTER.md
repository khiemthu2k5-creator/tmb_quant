# 02. Temporal Killzones, Macro Windows & Regime Filters

Chiến lược đảo chiều theo thanh khoản (**Mean-Reversion after Sweep**) chỉ hoạt động có kỳ vọng dương khi thị trường nằm đúng **thời điểm thanh khoản tổ chức** và đúng **trạng thái biến động (Regime)**.

---

## 1. Session Killzones & Algorithmic Macro Windows (Giờ EST / UTC-4)

| Session / Window | Khung giờ (EST) | Khung giờ (VN / UTC+7) | Hành vi thuật toán đặc trưng | Trạng thái cho phép |
| :--- | :---: | :---: | :--- | :--- |
| **Asian Range** | `20:00 - 00:00` | `07:00 - 11:00` | Tích lũy biên độ hẹp, xây dựng `Asia High / Asia Low`. | **CHỈ ĐÁNH DẤU LP** (Không trade) |
| **London Open Killzone** | `02:00 - 05:00` | `13:00 - 16:00` | Tạo *Judas Swing*: quét `Asia High/Low` rồi đảo chiều tạo cực trị ngày. | **PRIMARY (Ưu tiên cao)** |
| **NY AM Killzone** | `08:30 - 11:00` | `19:30 - 22:00` | Thanh khoản lớn nhất ngày (Tin tức Mỹ + Mở cửa NYSE `09:30`). | **OPTIMAL (Ưu tiên số 1)** |
| **London Close** | `10:30 - 12:00` | `21:30 - 23:00` | Tổ chức chốt lời phiên Âu, thường đảo chiều hồi về Equilibrium. | **SECONDARY (Chọn lọc)** |
| **NY PM Killzone** | `13:30 - 16:00` | `00:30 - 03:00` | Quét thanh khoản buổi trưa (`NY Lunch Low/High`) hoặc chạy tiếp xu hướng. | **SELECTIVE (Giảm size 50%)** |

### Algorithmic Macro Windows (`XX:50 - XX:10`)
Trong phiên **London** và **NY AM**, thuật toán giao dịch liên ngân hàng thường tái định giá và quét thanh khoản mạnh nhất trong các cửa sổ 20 phút quanh mốc tròn giờ:
- `08:50 - 09:10 EST` (Pre-Equity Open Macro)
- `09:50 - 10:10 EST` (NY Equity Open Repricing Macro — **tỷ lệ xuất hiện LGEM chuẩn cao nhất**)
- `10:50 - 11:10 EST` (London Close / Morning High-Low Sweep Macro)

---

## 2. Volatility & Statistical Regime Classifier

Trước khi kích hoạt State Machine, hệ thống đo 3 chỉ số Regime để tránh giao dịch trong thị trường "chết thanh khoản" hoặc "bão xu hướng":

### 2.1. Hurst Exponent ($H$) — Phân biệt Mean-Reverting vs. Trending
Tính trên chuỗi lợi suất log khung `15m` (100 nến gần nhất) bằng phương pháp *Rescaled Range (R/S)*:
- **$H < 0.45$:** Thị trường mang tính chất **Mean-Reverting** $\rightarrow$ Lý tưởng cho LGEM (giá quét LP sẽ bật lại nhanh).
- **$0.45 \le H \le 0.58$:** Thị trường **Random Walk / Balanced** $\rightarrow$ Giao dịch bình thường khi có đủ điều kiện `WBR` + `MSS`.
- **$H > 0.65$:** Thị trường **Strong Persistent Trend** $\rightarrow$ **CẤM đánh ngược xu hướng HTF**, chỉ chấp nhận LGEM thuận theo xu hướng chính trên khung `4H/1D`.

### 2.2. ATR Percentile Rank & Spread Gate
- **ATR Percentile (`ATR_pct`):** So sánh `ATR(14)` hiện tại với 100 phiên trước đó trên khung `15m`.
  - Nếu `ATR_pct < 15%`: Thị trường quá ảm đạm (Low-Volatility Chop) $\rightarrow$ **Bỏ qua** vì FVG quá mỏng, dễ bị quét spread.
  - Nếu `ATR_pct > 95%`: Biến động cực đoan (News Spike / Flash Crash) $\rightarrow$ **Bỏ qua** hoặc giảm 50% size và nới SL.
- **Spread-to-SL Ratio:**
  $$\frac{\text{Current Spread}}{\left|\text{Entry} - \text{SL}\right|} \le 0.12 \quad (\text{Spread không vượt quá } 12\% \text{ khoảng cách Stop-Loss})$$

---

## 3. SMT Divergence (Smart Money Technique) — Bộ lọc xác nhận đa tài sản

Khi giao dịch các tài sản có tương quan thuận cao, **SMT Divergence** là tín hiệu xác nhận cú quét thanh khoản cực kỳ đắt giá:

| Cặp tài sản tương quan | Bearish SMT (Tín hiệu Sell mạnh) | Bullish SMT (Tín hiệu Buy mạnh) |
| :--- | :--- | :--- |
| **Index Futures:** `ES (S&P 500)` vs `NQ (Nasdaq)` | `NQ` quét qua đỉnh cũ (`Higher High`), nhưng `ES` thất bại không tạo đỉnh cao hơn (`Lower High`). | `NQ` quét thủng đáy cũ (`Lower Low`), nhưng `ES` giữ được đáy cao hơn (`Higher Low`). |
| **FX Majors:** `EUR/USD` vs `GBP/USD` | Một cặp quét đỉnh cũ, cặp kia không vượt qua được đỉnh tương ứng. | Một cặp quét đáy cũ, cặp kia tạo đáy cao hơn. |
| **Crypto:** `BTC/USDT` vs `ETH/USDT` | `ETH` (hoặc `BTC`) quét đỉnh thanh khoản, đồng còn lại suy yếu không phá đỉnh. | Một đồng quét đáy thanh khoản, đồng còn lại tạo phân kỳ đáy cao hơn. |

> **Quy tắc chấm điểm Confluence:** Nếu một setup LGEM có thêm **SMT Divergence**, xác suất thắng tăng đáng kể và được phép nâng mức rủi ro từ `0.5%` lên `1.0%` (Max Tier).
