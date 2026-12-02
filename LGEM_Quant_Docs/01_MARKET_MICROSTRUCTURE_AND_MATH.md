# 01. Formal Market Microstructure & Mathematical Definitions

Để mô hình có thể kiểm thử định lượng (**Zero-Discretion Backtesting**) và vận hành bởi AI Agent / thuật toán, mọi khái niệm Price Action được lượng hóa thành biểu thức toán học trên chuỗi thời gian OHLCV $\mathcal{D} = \{(O_t, H_t, L_t, C_t, V_t)\}_{t=1}^T$.

---

## 1. Liquidity Pool (`LP`) & Structural Extremes

### 1.1. Fractal Swing Point Definition
Một nến tại chỉ số $t$ được xác định là **Swing High** ($SH_t$) bậc $k$ nếu và chỉ nếu:
$$H_t > \max_{i \in [t-k, t-1]} H_i \quad \land \quad H_t > \max_{j \in [t+1, t+k]} H_j$$
Tương tự, **Swing Low** ($SL_t$) bậc $k$:
$$L_t < \min_{i \in [t-k, t-1]} L_i \quad \land \quad L_t < \min_{j \in [t+1, t+k]} L_j$$
- **Khung HTF (`1H / 4H`):** Sử dụng $k = 3$ hoặc $k = 5$ để lọc nhiễu cấu trúc lớn.
- **Khung LTF (`1m / 5m`):** Sử dụng $k = 2$ để phản ứng nhanh với đảo chiều vi mô.

### 1.2. Liquidity Pool Density Score ($\mathcal{L}_{\text{score}}$)
Không phải đỉnh/đáy nào cũng có lượng Stop-Loss như nhau. Một vùng giá $P^*$ có điểm mật độ thanh khoản cao khi hội tụ nhiều yếu tố:
$$\mathcal{L}_{\text{score}}(P^*) = w_1 \mathbb{I}_{\text{EQH/EQL}} + w_2 \mathbb{I}_{\text{PDH/PDL}} + w_3 \mathbb{I}_{\text{Session\_HL}} + w_4 \cdot \min\left(\frac{\text{Touches}(P^*)}{3}, 1\right)$$
- **Equal Highs / Lows (`EQH / EQL`):** Hai hoặc nhiều đỉnh/đáy có khoảng cách giá thỏa mãn:
  $$|H_a - H_b| \le 0.10 \times \text{ATR}_{14}$$
- **Mức ưu tiên:** $\mathcal{L}_{\text{score}} \ge 0.60$ (ví dụ: `PDH/PDL` hoặc `Asia High/Low` trùng với `EQH/EQL`).

---

## 2. Liquidity Sweep Kinematics (Động học cú quét thanh khoản)

Một cú quét thanh khoản (**Liq Grab**) tại đỉnh $\text{LP}_{\text{high}}$ được xác nhận khi giá thỏa mãn đồng thời 3 điều kiện định lượng:

### 2.1. Penetration & Recovery Condition
- **Single-Candle Sweep:** $H_t > \text{LP}_{\text{high}}$ **VÀ** $C_t < \text{LP}_{\text{high}}$.
- **Multi-Candle Sweep (Tối đa $N=3$ nến):** Giá vượt $\text{LP}_{\text{high}}$ tại $t_0$ nhưng phải đóng cửa trở lại dưới $\text{LP}_{\text{high}}$ tại $t \in [t_0, t_0 + 2]$.

### 2.2. Wick-to-Body Ratio (`WBR`) & Tail Penetration Ratio (`TPR`)
1. **Wick-to-Body Ratio (`WBR`):** Đo lường áp lực từ chối giá ngay tại vùng thanh khoản:
   $$\text{WBR}_{\text{bear}} = \frac{H_t - \max(O_t, C_t)}{\max(|C_t - O_t|, \epsilon)} \ge 1.5, \qquad \text{WBR}_{\text{bull}} = \frac{\min(O_t, C_t) - L_t}{\max(|C_t - O_t|, \epsilon)} \ge 1.5$$
2. **Tail Penetration Ratio (`TPR`):** Đảm bảo cú quét không đâm quá sâu biến thành phá vỡ xu hướng thật:
   $$\text{TPR} = \frac{H_t - \text{LP}_{\text{high}}}{\text{ATR}_{14}^{\text{HTF}}} \in [0.05, \; 0.85]$$
   *(Nếu $\text{TPR} < 0.05$: chưa quét đủ sâu để kích hoạt cụm Stop-Loss; nếu $\text{TPR} > 0.85$: động lượng breakout quá mạnh, có nguy cơ thành Trend Continuation).*

---

## 3. Displacement, Volume Anomaly & MSS vs. Inducement

### 3.1. Displacement Z-Score ($Z_{\text{body}}$ & $Z_{\text{vol}}$)
Sau cú quét, dòng tiền tổ chức phải xuất hiện bằng một nhịp đẩy xung lực mạnh (Displacement), đo qua Z-Score thân nến và khối lượng so với cửa sổ trượt $M = 20$ nến gần nhất:
$$Z_{\text{body}, t} = \frac{|C_t - O_t| - \mu_{\text{body}, 20}}{\sigma_{\text{body}, 20}} \ge 1.5, \qquad Z_{\text{vol}, t} = \frac{V_t - \mu_{\text{vol}, 20}}{\sigma_{\text{vol}, 20}} \ge 1.0$$

### 3.2. Phân biệt Market Structure Shift (`MSS`) và Inducement (`IDM`)
Đây là điểm mấu chốt giúp tránh bẫy chết người của Smart Money:
- **Inducement (`IDM`):** Đỉnh/đáy hồi quy phụ nằm ngay sát vùng quét nhưng **không dẫn đến cực trị mới** hoặc không có xung lực phá vỡ. Nếu vào lệnh ngay khi vừa phá `IDM`, bạn rất dễ trở thành thanh khoản cho nhịp quét thứ 2.
- **Valid MSS:** Nến Displacement phải đóng cửa dứt khoát (`Body Close`, không tính râu) vượt qua **đỉnh/đáy gần nhất đã trực tiếp tạo ra cực trị trước khi quét** (True Structural Pivot).

---

## 4. Imbalance Array: FVG, iFVG & Optimal Trade Entry (`OTE`)

### 4.1. Fair Value Gap (`FVG`) & Depth Threshold
Xét cụm 3 nến liên tiếp $(t, t+1, t+2)$ trong nhịp Displacement:
- **Bullish FVG:** $L_{t+2} > H_t$, vùng đệm $[H_t, L_{t+2}]$.
- **Bearish FVG:** $H_{t+2} < L_t$, vùng đệm $[H_{t+2}, L_t]$.
- **Minimum Depth Filter:**
  $$\text{FVG\_Depth} = \begin{cases} L_{t+2} - H_t & \text{(Bullish)} \\ L_t - H_{t+2} & \text{(Bearish)} \end{cases} \ge 0.25 \times \text{ATR}_{14}^{\text{LTF}}$$
- **Consequent Encroachment (`CE`):** Trung điểm của FVG: $\text{CE} = \frac{\text{FVG}_{\text{high}} + \text{FVG}_{\text{low}}}{2}$.

### 4.2. Inverse Fair Value Gap (`iFVG`) — Mô hình thay thế khi không có FVG thuận
Nếu cú quét tạo ra một FVG theo chiều quét trước đó, và giá lập tức đóng cửa thân nến xuyên qua phá vỡ hoàn toàn FVG đó theo chiều đảo chiều, FVG bị phá vỡ trở thành **iFVG** và đóng vai trò tương đương vùng Entry Limit.

### 4.3. Premium / Discount & OTE Confluence
Xét biên độ từ cực trị cú quét ($P_{\text{sweep}}$) đến đỉnh/đáy của nhịp MSS ($P_{\text{mss}}$):
- **Equilibrium ($50\%$):** $P_{\text{eq}} = 0.5 \times (P_{\text{sweep}} + P_{\text{mss}})$.
- **Optimal Trade Entry (`OTE`):** Vùng thoái lui Fibonacci $[61.8\%, 78.6\%]$ (tâm điểm $70.5\%$).
- **Quy tắc hợp lưu:** Điểm vào lệnh tối ưu là giao điểm giữa **FVG** (hoặc **Order Block**) nằm hoàn toàn trong vùng **Discount** (cho lệnh Buy, $P < P_{\text{eq}}$) hoặc **Premium** (cho lệnh Sell, $P > P_{\text{eq}}$).
