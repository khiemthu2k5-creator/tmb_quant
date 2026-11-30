# 20. Kỹ Thuật Số Học MQL5 $O(1)$: Ring-Buffer, Welford Incremental & Kiến Trúc EA

## 1. Kiến trúc Module hóa (`Include/QM5H/`)
Để đảm bảo độ trễ vòng lặp `OnTick()` ở mức dưới $50\ \mu\text{s}$ và tách biệt rõ tầng giải tích số khỏi tầng khớp lệnh MetaTrader 5:

```text
Experts/QM5H_HybridEA.mq5
Include/QM5H/
├── CBinaryConfig.mqh      // Đọc nhị phân 128B (.bin) + CRC32 + Nạp Bytecode (.qbc)
├── CQuantEstimators.mqh   // Ring-buffer O(1) Welford, Joseph Kalman, R/S+DFA, OU MLE, BNS
├── CGateRegister.mqh      // Thanh ghi bit 64-bit & Roll/Kyle/Amihud Filters
├── CRiskTargeting.mqh     // Merton/Quarter-Kelly, EWMA Vol, Margin Guard, Hard Cut
├── CSingleEngine.mqh      // Engine A: Impulse Entry, Atomic SL/TP, Ratchet Trailing
├── CDcaEngine.mqh         // Engine B: Convex Z-Score Grid, HJB Skew TP
└── CHybridArbiter.mqh     // Hybrid Automaton, QBC1 Stack VM, Position Rehydration
```

## 2. Thuật toán tăng dần $O(1)$ (Incremental Streaming Algorithms)
Tránh tính lại toàn bộ mảng $O(N^2)$ mỗi nến bằng bộ đệm vòng (Circular Ring Buffer) và công thức cập nhật số học ổn định:

### 2.1. Welford Running Mean & Variance (Chống triệt tiêu số học)
Khi cập nhật tuần tự và loại bỏ phần tử cũ trong cửa sổ trượt $W$, sử dụng bộ tích lũy trung bình $\mu_t$ và tổng bình phương độ lệch $M_{2,t}$ (chống lỗi trừ hai số lớn gần bằng nhau trong IEEE-754 `double`):

$$\delta_1 = x_t - \mu_{t-1}, \qquad \mu_t = \mu_{t-1} + \frac{x_t - x_{t-W}}{W}, \qquad \hat{\sigma}_t^2 = \frac{M_{2,t}}{W - 1}$$

### 2.2. Cập nhật trượt AR(1) OLS cho Ornstein–Uhlenbeck ($O(1)$ per bar)
Duy trì 5 tổng trượt $(\sum X_{-1},\ \sum X_0,\ \sum X_{-1}^2,\ \sum X_0^2,\ \sum X_{-1} X_0)$ trong bộ đệm vòng kích thước $M = 120$: cộng thêm nến mới vào và trừ đi nến vừa thoát khỏi cửa sổ, giúp tính chính xác $\hat{b}, \hat{\theta}, t_{1/2}, t_{\text{DF}}$ trong thời gian hằng số $O(1)$.

## 3. Quy trình thực thi sự kiện MT5
1. **`OnInit()`:** Kiểm tra kích thước + CRC32 `xauusd_hybrid_v1.bin` (`0x403D1F4F`), kiểm tra CRC16 `rule_program_v1.qbc` (`0x61D9`), nạp dữ liệu lịch sử tối thiểu `256` nến, chạy `RehydrateFromTerminal()`.
2. **`OnTick()`:** Chỉ giám sát biến động tức thời nguy cấp (`HardEquityCut` $12\%$, khớp giá `Skewed Basket TP`, cập nhật `BE/Trailing` theo deadband).
3. **`OnNewBar()`:** Cập nhật toàn bộ Estimator → Cập nhật `GateRegister` → Chạy `QBC1 VM` → Giao dịch nguyên tử `CTrade`.
