# 13. Ôtômat Lai Ngẫu Nhiên (Stochastic Hybrid Automaton) & Phát Hiện Trôi $D_{\text{KL}}$

## 1. Hình thức hóa Bộ điều phối dưới dạng Stochastic Hybrid Automaton
Hệ thống điều phối được định nghĩa như một bộ 8 thành phần:

$$\mathcal{H} = (Q,\ X,\ \text{Init},\ f,\ \text{Inv},\ E,\ G,\ R)$$

Trong đó:
- $Q = \{\text{IDLE}, \text{SINGLE\_ACTIVE}, \text{DCA\_ACTIVE}, \text{DCA\_FREEZE}, \text{COOLDOWN}\}$ là tập trạng thái rời rạc độc quyền.
- $X \subset \mathbb{R}^d$ là không gian trạng thái liên tục $(\hat{p}_t, \hat{v}_t, \hat{H}_t, \hat{\theta}_t, \sigma_t, E_t)$.
- $\text{Inv}(q)$ là miền bất biến cho phép trạng thái tiếp tục giữ nguyên $q$ (ví dụ trong `DCA_ACTIVE`: $\text{DD}_t < 12\%$ và $\hat{H}_t \le 0.60$).
- $E \subset Q \times Q$ là tập cạnh chuyển trạng thái được bảo vệ bởi **Guard Boolean Predicate $G(e)$** (kiểm tra bằng phép toán bitwise trên `GateRegister`).

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> SINGLE_ACTIVE: "G_ops && Bit8 && Bit10/11 && SigA"
    IDLE --> DCA_ACTIVE: "G_ops && Bit9 && Bit14 && SigB"
    SINGLE_ACTIVE --> COOLDOWN: "TP || SL || TrailStop"
    DCA_ACTIVE --> DCA_FREEZE: "H > 0.60 || NewsBlackout || JumpShock"
    DCA_ACTIVE --> COOLDOWN: "SkewedBasketTP || HardEquityCut"
    DCA_FREEZE --> COOLDOWN: "SkewedBasketTP || HardEquityCut"
    COOLDOWN --> IDLE: "BarsSinceExit >= CooldownEff"
```

## 2. Phát hiện trôi phân phối bằng Kullback–Leibler Divergence ($D_{\text{KL}}$)
Một rủi ro kinh điển của chiến lược định lượng là **Concept / Regime Drift**: phân phối lợi suất thực tế $P_{\text{live}}$ lệch dần khỏi phân phối kỳ vọng lịch sử $P_{\text{ref}}$ dùng để hiệu chỉnh bộ lọc Kalman/OU.

Trên cửa sổ trượt $W = 100$ nến, rời rạc hóa chuỗi log-return chuẩn hóa thành $B = 10$ khoảng (bins) và tính độ phân kỳ Kullback–Leibler có làm trơn Laplace:

$$D_{\text{KL}}(P_{\text{live}} \parallel P_{\text{ref}}) = \sum_{i=1}^{B} P_{\text{live}}(i) \ln\left(\frac{P_{\text{live}}(i)}{P_{\text{ref}}(i)}\right) \ge 0$$

- Khi $D_{\text{KL}} > \tau_{\text{KL}}$ (ví dụ ngưỡng cảnh báo phân kỳ cấu trúc thị trường), Arbiter giảm hệ số Kelly xuống $50\%$ hoặc chuyển sang trạng thái phòng thủ cho đến khi phân phối ổn định lại.

## 3. Bất biến tái dựng trạng thái (Crash-Safe Rehydration)
Hàm `RehydrateFromTerminal()` trong `OnInit()` duy trì tính đẳng lũy (idempotency): đọc danh sách vị thế mở thực tế từ MT5 (`magic_number = 20261128`), tái tạo chính xác trạng thái $q \in Q$, chỉ số `active_dca_layers` (bits `20..23`) và giá trị Skewed TP hiện hành, đảm bảo khởi động lại terminal bất kỳ lúc nào cũng không làm sai lệch trạng thái FSM.
