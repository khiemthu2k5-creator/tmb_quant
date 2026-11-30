# 22. Giám Sát Forward Test Bằng Wald SPRT & Checklist Hạ Tầng VPS

## 1. Kiểm định tỷ số xác suất tuần tự Wald (Sequential Probability Ratio Test — SPRT)
Khi chạy Forward Test trên tài khoản Demo/Cent, không chờ đủ hàng trăm lệnh mới đánh giá bằng cảm tính. Hệ thống theo dõi chuỗi lợi nhuận chuẩn hóa $\{R_1, R_2, \dots, R_n\}$ theo kiểm định **Wald SPRT** phân biệt hai giả thuyết:
- $H_0$: Hệ thống không có lợi thế thực tế ($\mu_R \le 0$).
- $H_1$: Hệ thống giữ đúng kỳ vọng thiết kế ($\mu_R = \mu_{\text{target}} > 0$).

Tính hàm log-likelihood ratio tích lũy qua từng lệnh đóng:

$$\Lambda_n = \sum_{i=1}^{n} \ln\frac{f(R_i \mid H_1)}{f(R_i \mid H_0)}$$

Với sai lầm loại I ($\alpha = 0.05$) và loại II ($\beta = 0.10$), hai ngưỡng quyết định là $A = \ln\frac{1 - \beta}{\alpha} \approx 2.89$ và $B = \ln\frac{\beta}{1 - \alpha} \approx -2.25$:
- $\Lambda_n \ge A$: Bác bỏ $H_0$, xác nhận thống kê hệ thống đang vận hành đúng edge thiết kế.
- $\Lambda_n \le B$: Bác bỏ $H_1$, **dừng ngay EA** để kiểm tra trôi phân phối hoặc thay đổi vi cấu trúc broker.
- $B < \Lambda_n < A$: Tiếp tục quan sát (với quy mô vốn thử nghiệm nhỏ).

## 2. Lộ trình 3 pha triển khai
1. **Pha 1 — Demo Execution Parity (2–4 tuần):** Đối chiếu log giao dịch thực tế với backtest chạy lại trên đúng dữ liệu tick của broker đó để xác nhận bằng `0` lỗi repaint.
2. **Pha 2 — Cent / Micro Live (4–8 tuần):** Đo đạc **Implementation Shortfall** (chênh lệch giữa giá tín hiệu và giá khớp thực), kiểm tra hành vi rehydrate khi restart và đóng băng lúc tin đỏ.
3. **Pha 3 — Production Scale:** Chỉ mở rộng vốn khi $\Lambda_n$ tiến về biên chấp nhận và drawdown nằm trong dải phân vị Monte Carlo.

## 3. Checklist kỹ thuật VPS & MT5 Terminal
- [ ] **Latency:** Đặt VPS cùng datacenter với server broker (`ping < 15 ms`).
- [ ] **Binary Integrity:** Nạp [xauusd_hybrid_v1.bin](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/xauusd_hybrid_v1.bin) (`CRC32 0x403D1F4F`) và [rule_program_v1.qbc](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/rule_program_v1.qbc) (`CRC16 0x61D9`) vào `MQL5\Files\QM5H\`.
- [ ] **Fault Tolerance:** Bật Task Scheduler tự khởi động lại terminal khi reboot, vô hiệu hóa Windows Update tự động trong giờ phiên Âu–Mỹ.
- [ ] **Telemetry & Alerting:** Cảnh báo tức thời qua Telegram/Push nếu `GateRegister` xuất hiện bit `35` (`EXEC_KILL_SWITCH_TRIPPED`) hoặc bit `19` (`ARB_RECOVERY_FREEZE`).
