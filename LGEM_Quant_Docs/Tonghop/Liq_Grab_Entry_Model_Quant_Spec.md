# Liquidity Grab Entry Model (LGEM v2.0) — Master Index

Bộ đặc tả định lượng **LGEM v2.0** đã được tách thành **7 module chuyên sâu** theo chuẩn Institutional Quant Research Repository trong thư mục `LGEM_Quant_Docs/`:

1. [00_README_OVERVIEW.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/00_README_OVERVIEW.md) — Kiến trúc tổng thể, sơ đồ luồng `Mermaid`, và tóm tắt 60 giây.
2. [01_MARKET_MICROSTRUCTURE_AND_MATH.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/01_MARKET_MICROSTRUCTURE_AND_MATH.md) — Toán học `LP Density`, `WBR >= 1.5`, `TPR`, `Displacement Z-Score`, `True MSS vs Inducement`, `FVG / iFVG / OTE`.
3. [02_TEMPORAL_KILLZONES_AND_REGIME_FILTER.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/02_TEMPORAL_KILLZONES_AND_REGIME_FILTER.md) — Killzones, Macro Windows (`XX:50 - XX:10`), `Hurst Exponent`, `ATR Percentile`, và `SMT Divergence`.
4. [03_EXECUTION_STATE_MACHINE.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/03_EXECUTION_STATE_MACHINE.md) — Máy trạng thái hữu hạn (`S0 -> S7`), TTL, Invalidation Guards, 3 chế độ Entry & 3-Tier Take-Profit Scaling.
5. [04_QUANT_RISK_AND_PORTFOLIO_MATH.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/04_QUANT_RISK_AND_PORTFOLIO_MATH.md) — Position Sizing, Fractional Kelly, Expectancy Matrix, Risk of Ruin, Circuit Breakers & Correlation Cap.
6. [05_ALGORITHMIC_IMPLEMENTATION_AND_BACKTEST.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/05_ALGORITHMIC_IMPLEMENTATION_AND_BACKTEST.md) — Python Event-Driven Engine (`LGEMEngine`), PineScript v5 Skeleton & Walk-Forward Backtest Protocol.
7. [06_OPERATIONAL_PLAYBOOK_AND_EDGE_CASES.md](file:///d:/DU_AN_THONG_MINH/LGEM_Quant_Docs/06_OPERATIONAL_PLAYBOOK_AND_EDGE_CASES.md) — Ví dụ tính lệnh thực tế (`XAUUSD`), 6 bẫy tử thần & Pre-Trade Checklist.

- **Bản Word (.docx) tổng hợp để chia sẻ trực tiếp:** [Liq_Grab_Entry_Model_Quant_Spec.docx](file:///d:/DU_AN_THONG_MINH/Liq_Grab_Entry_Model_Quant_Spec.docx)
- **Schema cho AI Agent / Bot (.yaml):** [Liq_Grab_Entry_Model.agent.yaml](file:///d:/DU_AN_THONG_MINH/Liq_Grab_Entry_Model.agent.yaml)
