# 24. Tuyên Bố Minh Bạch Định Lượng, Giới Hạn Mô Hình & Ghi Chú Phát Hành (`v1.0`)

## 1. Tuyên bố minh bạch & Miễn trừ trách nhiệm
- **Bác bỏ tuyệt đối tuyên bố "100% Win":** Như đã chứng minh hình thức tại [02_math_winrate_vs_tail_risk.md](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/02_math_winrate_vs_tail_risk.md) bằng Định lý FTAP (không Arbitrage) và Định lý dừng tùy chọn Doob, không tồn tại hệ thống giao dịch nào thắng 100% trong thị trường có phương sai hữu hạn.
- **Không bịa đặt kết quả hiệu năng:** Bộ chuyên luận 24 tài liệu này là **đặc tả toán học và kiến trúc phần mềm**, hoàn toàn không gán ghép các con số Win-rate, Profit Factor hay Sharpe Ratio chưa qua kiểm chứng trên dữ liệu real-tick.
- **Cảnh báo rủi ro ký quỹ:** Giao dịch CFD/XAUUSD tiềm ẩn rủi ro mất vốn nhanh do đòn bẩy và hiện tượng trượt giá/khoảng trống giá (gap). Bộ tài liệu và mã nguồn chỉ phục vụ mục đích nghiên cứu định lượng và giáo dục, không phải lời khuyên đầu tư tài chính.

## 2. Tổng hợp hệ thống mô hình định lượng đã tích hợp
- **Lọc nhiễu & Động học trạng thái:** Semimartingale Regime-Switching, Fractional Brownian Motion ($R/S$ + DFA-1), Lo–MacKinlay Heteroscedastic $VR(q)$, 2-State HMM Forward Filter + Shannon Entropy, Continuous-Discrete Kalman–Bucy (Joseph Form + NIS $\chi^2$ Gate), Garman–Klass Range Volatility.
- **Điều khiển tối ưu & Quản trị tồn kho:** Free-Boundary Optimal Stopping, Itô/MLE Ornstein–Uhlenbeck + DF t-stat, Fokker–Planck Convex Z-Score Grid, HJB Avellaneda–Stoikov Inventory Skew, EVT GPD / Rockafellar–Uryasev $\text{CVaR}_{99\%}$ + Lundberg Bound.
- **Quản trị vốn & Kiểm định:** Merton / Quarter-Kelly, EWMA ($\lambda=0.94$), BNS Bipower Variation Jump Test + CUSUM, Kullback–Leibler $D_{\text{KL}}$ Drift Detector, CPCV / PBO / Circular Block Bootstrap / Deflated Sharpe Ratio, Wald SPRT.
- **Tầng máy & Mã hóa thật:** Thanh ghi Boolean 64-bit, khung cấu hình IEEE-754 + GF(2) CRC32 `128B` ([xauusd_hybrid_v1.bin](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/xauusd_hybrid_v1.bin), `CRC32 0x403D1F4F`), luồng `1024-bit` thô ([xauusd_hybrid_v1_bits.txt](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/xauusd_hybrid_v1_bits.txt)), Stack VM `QBC1` `87B` ([rule_program_v1.qbc](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/rule_program_v1.qbc), `CRC16 0x61D9`) và công cụ [preset_codec.py](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/tools/preset_codec.py).

## 3. Lịch sử phát hành
- **`v1.0.0` (2026-11-28):** Phát hành trọn bộ 24 chuyên đề Quant Monograph + Công cụ codec nhị phân, chuỗi 1024-bit, bảng phân rã IEEE-754 và giả lập Stack VM `QBC1`.
