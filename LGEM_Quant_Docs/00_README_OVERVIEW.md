---
model_id: LGEM-ALPHA-02
name: Liquidity Grab Entry Model
version: 2.0.0
classification: INSTITUTIONAL_QUANT_SPECIFICATION
strategy_type: microstructure_liquidity_sweep_reversal
asset_classes: [FX_MAJORS, INDEX_FUTURES, CRYPTO_PERPS, METALS]
execution_architecture: deterministic_finite_state_machine
primary_timeframes:
  macro_narrative: [1D, 4H]
  liquidity_mapping: [1H, 15m]
  execution_trigger: [5m, 1m]
risk_framework:
  sizing: quarter_kelly_capped_fixed_fractional
  base_risk_per_trade_pct: 0.50
  max_risk_per_trade_pct: 1.00
  min_rr_ratio: 2.50
  daily_circuit_breaker_pct: 2.00
---

# Liquidity Grab Entry Model (LGEM v2.0) — Institutional Quant Monograph

> **Mục tiêu tài liệu:** Cung cấp một đặc tả hoàn chỉnh theo chuẩn **Quantitative Trading Desk**, kết hợp giữa **toán học vi mô thị trường (Market Microstructure)**, **máy trạng thái thuật toán (Deterministic FSM)** và **hướng dẫn thực chiến từng bước (Step-by-Step Playbook)** để cả **Trader**, **Quant Researcher** lẫn **AI Agent / Execution Bot** đều có thể đọc hiểu và triển khai nhất quán.

---

## 1. Bản đồ kiến trúc bộ tài liệu (Repository Map)

| Module | Tên tài liệu | Trọng tâm kỹ thuật | Đối tượng sử dụng |
| :---: | :--- | :--- | :--- |
| **00** | [00_README_OVERVIEW.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/00_README_OVERVIEW.md) | Kiến trúc tổng thể, bản đồ luồng dữ liệu, tư duy cốt lõi. | Tất cả |
| **01** | [01_MARKET_MICROSTRUCTURE_AND_MATH.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/01_MARKET_MICROSTRUCTURE_AND_MATH.md) | Toán học `LP`, `WBR`, `TPR`, `Z-Score`, `MSS` vs `IDM`, `FVG`, `iFVG`, `OTE`. | Quant / Bot / Trader |
| **02** | [02_TEMPORAL_KILLZONES_AND_REGIME_FILTER.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/02_TEMPORAL_KILLZONES_AND_REGIME_FILTER.md) | Killzones, Macro Windows, `Hurst Exponent`, `ATR Percentile`, `SMT Divergence`. | Quant / Researcher |
| **03** | [03_EXECUTION_STATE_MACHINE.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/03_EXECUTION_STATE_MACHINE.md) | Máy trạng thái hữu hạn `S0 -> S7`, TTL, Invalidation Guards, Scaling TP. | Bot / Execution Engine |
| **04** | [04_QUANT_RISK_AND_PORTFOLIO_MATH.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/04_QUANT_RISK_AND_PORTFOLIO_MATH.md) | Quarter-Kelly, Volatility Sizing, Expectancy, Risk of Ruin, Correlation Cap. | Risk Manager |
| **05** | [05_ALGORITHMIC_IMPLEMENTATION_AND_BACKTEST.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/05_ALGORITHMIC_IMPLEMENTATION_AND_BACKTEST.md) | Python Event-Driven Engine, PineScript v5 Skeleton, Walk-Forward Backtest. | Developer / AI Agent |
| **06** | [06_OPERATIONAL_PLAYBOOK_AND_EDGE_CASES.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/06_OPERATIONAL_PLAYBOOK_AND_EDGE_CASES.md) | Ví dụ tính lệnh thực tế, 6 bẫy tử thần (Failure Modes), Checklist & Journal. | Discretionary Trader |

---

## 2. Tư duy cốt lõi (Phiên bản 60 giây cho người mới)

Nếu gạt bỏ toàn bộ các công thức phức tạp, **LGEM** hoạt động dựa trên 1 quy luật bất biến của thanh khoản:

1. **Cá mập cần thanh khoản đối ứng để khớp lệnh lớn:** Khi một quỹ lớn muốn **BÁN** 100 triệu USD, họ cần hàng ngàn người đang muốn **MUA** tại cùng một mức giá để không bị trượt giá. Nơi duy nhất tập trung sẵn hàng ngàn lệnh Mua tự động chính là **Stop-Loss của phe Bán trước đó** (nằm ngay trên đỉnh cũ) và **lệnh Buy Stop của phe đánh Breakout**.
2. **Cú quét thanh khoản (Liquidity Grab / Stop Hunt):** Giá cố tình chọc râu vượt qua đỉnh cũ (hoặc đáy cũ) để kích hoạt toàn bộ đám lệnh Stop-Loss/Breakout đó, hấp thụ sạch thanh khoản, rồi lập tức rút râu quay đầu.
3. **Nguyên tắc vàng của LGEM:** Chúng ta **KHÔNG BAO GIỜ** bắt dao rơi lúc giá đang chọc râu. Chúng ta đứng ngoài quan sát, đợi cá mập quét xong và đẩy giá phá vỡ cấu trúc ngược lại (**Displacement + MSS**) tạo ra khoảng trống mất cân bằng (**FVG**), rồi mới kê lệnh **Limit** đi chung thuyền với cá mập.

---

## 3. Luồng xử lý tổng thể (End-to-End Architecture)

```mermaid
flowchart TD
    A[Market Data Stream: OHLCV + Correlated Pair] --> B{Regime & Temporal Gate}
    B -- Outside Killzone / News Blackout / High Spread --> Z[HOLD: No Trade]
    B -- Inside Killzone & Valid Volatility Regime --> C[Step 1: HTF Liquidity Pool Mapping]
    C --> D{Price Pierces LP & Closes Inside?}
    D -- Full-Body Breakout Close --> Z
    D -- Yes: Sweep Confirmed + WBR >= 1.5 --> E[Step 2: Check SMT Divergence & Inducement]
    E --> F{Displacement Z-Score >= 1.5 & MSS?}
    F -- Timeout > N Candles / No FVG --> Z
    F -- Confirmed --> G[Step 3: Identify FVG / OTE in Premium-Discount]
    G --> H{R:R >= 2.5 & Correlation Cap OK?}
    H -- No --> Z
    H -- Yes --> I[Step 4: Place Limit Order via Quarter-Kelly Size]
    I --> J[Active Trade Management: +1.5R BE & Multi-TP Scaling]
```
