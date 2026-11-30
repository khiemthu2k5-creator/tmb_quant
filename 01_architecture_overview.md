# 01. Kiến Trúc Điều Khiển Ngẫu Nhiên Lai (`QM5H v1.0` — Quant Stochastic Monograph)

## 1. Khung không gian xác suất & bài toán điều khiển lai
Trên một không gian xác suất lọc hoàn chỉnh $(\Omega, \mathcal{F}, \{\mathcal{F}_t\}_{t \ge 0}, \mathbb{P})$, động học giá tài sản $P_t$ (tham chiếu chuẩn `XAUUSD`) được mô hình hóa như một **quá trình chuyển pha ẩn (Regime-Switching Semimartingale)** chịu sự điều tiết của xích Markov rời rạc $S_t \in \{\text{Trend}, \text{MeanRevert}, \text{JumpNoise}\}$:

$$\frac{dP_t}{P_{t^-}} = \mu(S_t, \mathbf{x}_t)\,dt + \sigma(S_t, t)\,dB_t^{H(S_t)} + \int_{\mathbb{R}} (e^z - 1)\,\tilde{N}(dt, dz)$$

Trong đó:
- $B_t^{H}$ là chuyển động Brown phân thứ (**Fractional Brownian Motion**) đặc trưng bởi chỉ số Hurst phụ thuộc chế độ $H(S_t) \in (0, 1)$.
- $\tilde{N}(dt, dz) = N(dt, dz) - \nu(dz)\,dt$ là độ đo nhảy ngẫu nhiên **Lévy compensated Poisson random measure** mô tả các cú sốc thanh khoản/tin tức.

Hệ thống **QM5H (Quant MetaTrader 5 Hybrid)** là bộ điều khiển xung lực – tối ưu dừng hai động cơ $(\mathcal{U}_A, \mathcal{U}_B)$ với bộ chuyển mạch đo lường **Regime Arbiter**:
1. **Engine A ($\mathcal{U}_A$ — Impulse Trend Control):** Giải bài toán **Lọc Kalman–Bucy rời rạc + Chặn dừng tối ưu (Optimal Stopping)** khi chuỗi giá mang bộ nhớ dài dương ($H > 0.55$).
2. **Engine B ($\mathcal{U}_B$ — Stochastic Inventory Control):** Mô hình hóa phần dư quanh giá hợp lý như quá trình **Ornstein–Uhlenbeck** khi thị trường có tính hồi quy thống kê ($H < 0.45$, $t_{1/2}$ bị chặn), quản trị tồn kho theo nghiệm tiệm cận phương trình **Hamilton–Jacobi–Bellman (HJB)** kiểu Avellaneda–Stoikov.

> [!IMPORTANT]
> **Ranh giới giữa lý thuyết liên tục và thực thi MT5:** Các phương trình vi phân ngẫu nhiên (SDE), HJB và HMM trong bộ chuyên luận là mô hình toán học gốc dùng để dẫn xuất công thức và hiệu chỉnh tham số offline (Python). Khi chạy thời gian thực trên MQL5, hệ thống sử dụng bản rời rạc hóa số học ổn định (**Euler–Maruyama**, **Joseph-form Kalman**, **AR(1) OLS**, **Welford variance**, **QBC1 Bytecode VM**). Hệ thống **không** khẳng định tỷ lệ thắng 100% và **không** gán kết quả backtest giả lập.

## 2. Sơ đồ luồng Tensor Đặc Trưng & Điều Khiển Nhị Phân

```mermaid
flowchart TD
    MKT["Filtered Tick / Bar Stream F_t"] --> MIC["Microstructure Filters: Roll Spread, Kyle Lambda, EWMA Vol"]
    MIC -->|"Bitmask [0..7] != 0xFF"| CB["Circuit Breaker / Jump Lockout"]
    MIC -->|"Gate OK (0xFF)"| REG["Regime Estimator: Hurst R/S + DFA + VR(q) + 2-State HMM"]
    REG -->|"P(Trend|F_t) Dominant & H>0.55"| KLM["Engine A: 2-State Kalman + NIS Chi2 + Optimal Stopping"]
    REG -->|"P(MR|F_t) Dominant & H<0.45 & OU ADF OK"| OU["Engine B: OU MLE + Z-Score Convex Grid + HJB Skew TP"]
    REG -->|"Entropy H_ent High / Random Walk"| FLAT["FLAT / Zero Exposure"]
    KLM --> ARB["Stochastic Hybrid Automaton + Fractional Kelly"]
    OU --> ARB
    ARB --> VM["QBC1 Stack VM (.qbc) & 64-Bit GateRegister"]
    VM --> EXE["Atomic CTrade Execution + Rehydration"]
```

## 3. Bản đồ liên kết mã nguồn hiện hữu & 24 chuyên đề
- Tham chiếu logic nền: [xauusd_high_rr_100u.pine](file:///d:/DU_AN_THONG_MINH/xauusd_high_rr_100u.pine) và [rsi_pullback_original.pine](file:///d:/DU_AN_THONG_MINH/rsi_pullback_original.pine).
- Công cụ giải mã nhị phân & giả lập VM: [preset_codec.py](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/tools/preset_codec.py).

| Nhóm chuyên luận | Tài liệu | Trọng tâm toán học & kỹ thuật |
|---|---|---|
| **I. Nền tảng & Chế độ** | `01` – `04` | Semimartingale, Martingale & CRRA Ruin, fBm/DFA/HMM/Entropy, chuẩn ký hiệu |
| **II. Engine A (Đơn lệnh)** | `05` – `08` | Riccati/Joseph Kalman, NIS $\chi^2$, Free-boundary Stop, Roll/Kyle/Amihud |
| **III. Engine B (DCA)** | `09` – `12` | Itô/MLE Ornstein–Uhlenbeck, Fokker–Planck Grid, HJB Inventory Skew, EVT/CVaR |
| **IV. Điều phối & Vốn** | `13` – `15` | Hybrid Automaton + $D_{\text{KL}}$ Drift, Merton/Fractional Kelly, BNS Jump & CUSUM |
| **V. Giao thức Nhị phân** | `16` – `19` | Đại số Boolean 64-bit, IEEE-754/GF(2) CRC32 `.bin`, Small-step VM `.qbc`, 1024-bit dump |
| **VI. MQL5 & Kiểm chứng** | `20` – `24` | Ring-buffer $O(1)$, CPCV/PBO/DSR, Wald SPRT Forward Test, FMEA Post-mortem |
