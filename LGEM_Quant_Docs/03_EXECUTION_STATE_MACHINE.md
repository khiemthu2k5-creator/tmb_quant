# 03. Deterministic Execution State Machine (FSM)

Để loại bỏ hoàn toàn sự do dự khi vào lệnh (và giúp Bot thực thi không lỗi logic), quy trình giao dịch LGEM được mô hình hóa thành **Máy trạng thái hữu hạn (Deterministic Finite State Machine)** gồm 8 trạng thái từ `S0` đến `S7`.

---

## 1. Biểu đồ chuyển trạng thái (State Transition Diagram)

```mermaid
stateDiagram-v2
    [*] --> S0_IDLE
    S0_IDLE --> S1_HTF_LP_ARMED : In Killzone AND Price within 0.5*ATR of LP
    S1_HTF_LP_ARMED --> S0_IDLE : Left Killzone OR HTF Full-Body Breakout
    S1_HTF_LP_ARMED --> S2_SWEEP_DETECTED : Wick > LP AND Close inside AND WBR >= 1.5
    S2_SWEEP_DETECTED --> S0_IDLE : TTL > 5 LTF candles without MSS OR Re-sweep failed
    S2_SWEEP_DETECTED --> S3_MSS_FVG_CONFIRMED : Displacement Z >= 1.5 AND MSS AND FVG >= 0.25*ATR
    S3_MSS_FVG_CONFIRMED --> S0_IDLE : FVG not in Premium/Discount OR R:R < 2.5
    S3_MSS_FVG_CONFIRMED --> S4_LIMIT_PENDING : Place Limit Order at FVG / 50% CE
    S4_LIMIT_PENDING --> S0_IDLE : TP hit before fill OR TTL > 12 candles OR FVG invalidated
    S4_LIMIT_PENDING --> S5_POSITION_ACTIVE : Limit Order Filled
    S5_POSITION_ACTIVE --> S6_RISK_FREE_SCALING : Price >= +1.5R (Move SL to BE, Close 50% at +2.0R)
    S6_RISK_FREE_SCALING --> S7_CLOSED : TP2 / Runner Hit OR BE Stop Hit
    S5_POSITION_ACTIVE --> S7_CLOSED : Hard Stop-Loss Hit (-1.0R)
    S7_CLOSED --> S0_IDLE : Log Trade & Check Circuit Breaker
```

---

## 2. Đặc tả chi tiết từng State, Guard & Invalidation

| State | Điều kiện vào State (Entry Guard) | Time-To-Live (TTL) | Điều kiện hủy bỏ bắt buộc (Invalidation / Reset to `S0`) |
| :--- | :--- | :---: | :--- |
| **`S0_IDLE`** | Trạng thái mặc định chờ cơ hội. | $\infty$ | Chờ đến phiên Killzone tiếp theo nếu ngoài giờ. |
| **`S1_HTF_LP_ARMED`** | Giá tiến vào vùng $\text{LP} \pm 0.5 \cdot \text{ATR}_{14}^{\text{HTF}}$ trong Killzone. | Hết phiên Killzone | Một nến `1H` đóng cửa thân đặc vượt ra ngoài vùng LP và giữ vững trên đó. |
| **`S2_SWEEP_DETECTED`** | Râu nến quét LP ($\text{TPR} \in [0.05, 0.85]$), đóng nến rút chân với $\text{WBR} \ge 1.5$. | Tối đa `5` nến LTF | Giá đi ngang quá `5` nến trên LTF mà không có lực đẩy ngược lại, hoặc nến tiếp theo đóng thân đặc vượt đỉnh/đáy râu quét. |
| **`S3_MSS_FVG_CONFIRMED`** | Xuất hiện nến Displacement ($Z_{\text{body}} \ge 1.5$) đóng phá vỡ True MSS, tạo `FVG` ($\ge 0.25 \cdot \text{ATR}$) nằm trong vùng Premium/Discount. | Tức thời (`0` nến) | Không có FVG/iFVG hợp lệ, hoặc tỷ lệ `R:R` đến vùng thanh khoản đối diện `< 2.5`. |
| **`S4_LIMIT_PENDING`** | Đặt lệnh `Limit` tại mép FVG hoặc `50% CE`. SL đặt sau đỉnh/đáy quét $+ 0.1 \cdot \text{ATR}_{14}$. | Tối đa `12` nến LTF | **Rule hủy lệnh kinh điển:** Giá chạy chạm `75%` đường tới TP (hoặc chạm TP1) *trước khi* quay lại khớp Limit $\rightarrow$ Hủy ngay lệnh chờ. |
| **`S5_POSITION_ACTIVE`** | Lệnh Limit đã khớp trên thị trường. | Theo vị thế | Chạm Stop-Loss cứng (`-1.0R`). |
| **`S6_RISK_FREE_SCALING`** | Giá đạt `+1.5R`. | Theo vị thế | Dời SL về `Entry + Commission Buffer` (Breakeven). |
| **`S7_CLOSED`** | Đóng toàn bộ vị thế. | `1` tick | Ghi nhật ký giao dịch, cập nhật Daily Drawdown để kiểm tra Circuit Breaker. |

---

## 3. Ba chế độ vào lệnh (Entry Execution Profiles)

Tùy theo khẩu vị rủi ro và độ mạnh của cấu trúc, trader hoặc bot chọn 1 trong 3 mức đặt lệnh Limit:

1. **Aggressive Profile (`FVG Proximal Edge`):**
   - Đặt Limit ngay mép gần nhất của FVG.
   - *Ưu điểm:* Tỷ lệ khớp lệnh (Fill Rate) cao (`~80%`).
   - *Nhược điểm:* Khoảng cách SL rộng hơn, R:R thấp hơn một chút.
2. **Optimal Profile (`Consequent Encroachment - 50% FVG` — Khuyên dùng):**
   - Đặt Limit tại trung điểm $\text{CE} = (\text{FVG}_{\text{high}} + \text{FVG}_{\text{low}})/2$.
   - *Ưu điểm:* Cân bằng hoàn hảo giữa Fill Rate (`~65%`) và R:R tối ưu.
3. **Conservative / Sniper Profile (`OTE 70.5%` / `Order Block Mean Threshold`):**
   - Đặt Limit tại mức `70.5%` Fibonacci hoặc 50% thân nến Order Block gốc.
   - *Ưu điểm:* R:R cực khủng (`1:4` đến `1:8`).
   - *Nhược điểm:* Tỷ lệ lỡ tàu (Missed Trades) cao (`~50%`).

---

## 4. Chiến lược chốt lời đa tầng (Multi-Tier Take-Profit Scaling)

Thay vì đóng 100% lệnh tại một điểm duy nhất, LGEM sử dụng cơ chế **3-Tier Scaling** để vừa bảo vệ lợi nhuận vừa ăn trọn sóng lớn:

- **Mốc kích hoạt `+1.5R` (Risk Removal):** Dời Stop-Loss của toàn bộ vị thế về Hòa vốn (`Breakeven`). Từ thời điểm này, lệnh có rủi ro bằng **0**.
- **TP1 (`+2.0R` hoặc Internal Liquidity Pool):** Chốt **50% khối lượng** để khóa lợi nhuận tiền mặt.
- **TP2 (`Opposing HTF Liquidity Pool`):** Chốt **30% khối lượng** tại vùng đỉnh/đáy đối diện trên khung `15m / 1H`.
- **Runner (`20% còn lại`):** Trailing Stop theo đỉnh/đáy Swing cấu trúc khung `5m` cho đến khi giá chạm `HTF Draw on Liquidity` (khung `4H / Daily`) hoặc bị quét Trailing.
