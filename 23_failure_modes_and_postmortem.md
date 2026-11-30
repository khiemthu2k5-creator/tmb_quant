# 23. Phân Tích Chế Độ Lỗi (FMEA) & Giao Thức Hậu Kiểm Định Lượng

## 1. Ma trận FMEA (Failure Modes and Effects Analysis)
Đánh giá mức độ nghiêm trọng của từng lỗi cấu trúc theo chỉ số ưu tiên rủi ro $\text{RPN} = S \times O \times D$ (Severity $\times$ Occurrence $\times$ Detection, thang $1\text{–}10$):

| Mã lỗi | Chế độ thất bại | Cơ chế vật lý / thống kê | RPN tham chiếu | Hàng rào cô lập trong `QM5H` |
|---|---|---|---|---|
| **FM-01** | **Regime Transition Shock** | Chuỗi đang dừng ($H < 0.45$) đột ngột bị cú nhảy Lévy bẻ thành trend 1 chiều khi rổ DCA đang mở | Cao (Tail Event) | `ARB_RECOVERY_FREEZE` + BNS Jump $\hat{J}_t$ + `HardEquityCut (12%)` |
| **FM-02** | **Liquidity Black Hole / Spread Explosion** | Rollover hoặc tin sốc làm Roll's $s_{\text{eff}}$ và Kyle's $\lambda$ tăng vọt khi đóng rổ | Cao | Khóa Rollover cứng + `GATE_SPREAD_OK` + `MarginLevel >= 500%` |
| **FM-03** | **Kalman Covariance Collapse / Divergence** | Sai số số học làm $\mathbf{P}_{t\|t}$ mất tính xác định dương khi chạy liên tục nhiều tháng | Trung bình – Cao | **Joseph-Form Covariance Update** + NIS $\chi^2$ gating |
| **FM-04** | **Multiple-Testing Overfitting** | Tham số tối ưu trên nhiễu quá khứ dẫn tới $D_{\text{KL}}$ trôi nhanh khi live | Cao | Kiểm định **CPCV (PBO < 0.25)** + **DSR $\ge 0.95$** + **Wald SPRT** |
| **FM-05** | **Terminal Crash Mid-Basket** | Mất kết nối giữa lúc đang giữ $n > 1$ tầng DCA | Trung bình | `RehydrateFromTerminal()` từ Order Comment & Magic Number |

## 2. Giao thức truy vết pháp y (Forensic Log Replay)
Mỗi khi xảy ra biến cố `EXEC_KILL_SWITCH_TRIPPED` hoặc `Wald SPRT` chạm biên $B$:
1. Trích xuất toàn bộ bản ghi `Timestamp | GateReg64 | H | VR | P(Trend) | KalmanVel | NIS_Chi2 | ZScore | OU_HL | D_KL` của 72 giờ gần nhất.
2. Nạp lại `GateRegister` vào trình giả lập `QBC1` trong [preset_codec.py](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/tools/preset_codec.py) để xác nhận xem quyết định thực thi có khớp 100% với đặc tả bytecode hay không.
3. Phân loại rành mạch: sự kiện thuộc phân phối đuôi đã lường trước trong Monte Carlo (chấp nhận lỗ kỷ luật $12\%$, tuyệt đối không gỡ tay gấp thếp) hay thuộc lỗi hạ tầng/broker (sửa điều kiện lọc vi cấu trúc).
