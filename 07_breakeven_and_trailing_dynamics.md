# 07. Biên Tự Do Dừng Tối Ưu (Free-Boundary Optimal Stopping), Breakeven & Trailing

## 1. Diễn giải Breakeven & Trailing theo bài toán Optimal Stopping
Khi đã mở một vị thế tại $P_{\text{entry}}$ với SL ban đầu $\Delta_{\text{SL}, 0}$, quá trình lợi nhuận chuẩn hóa theo đơn vị rủi ro là:

$$R_t = \frac{\text{dir} \cdot (P_t - P_{\text{entry}})}{\Delta_{\text{SL}, 0}}$$

Xét bài toán tìm thời điểm dừng $\tau \in \mathcal{T}$ tối đa hóa kỳ vọng chiết khấu lợi nhuận sau chi phí ma sát $c$:

$$V(r) = \sup_{\tau} \mathbb{E}\left[e^{-\rho \tau} (R_\tau - c)\right]$$

Nghiệm tổng quát của bài toán **biên tự do (free-boundary)** cho thấy tồn tại ngưỡng biên $b^*(t)$ phụ thuộc vào độ biến động và mức lợi nhuận tích lũy $M_t = \sup_{0 \le s \le t} R_s$: khi chưa đạt biên kích hoạt, tiếp tục giữ vị thế có giá trị kỳ vọng cao hơn đóng sớm; khi $M_t$ vượt qua ngưỡng chuyển pha, biên dừng phải dịch chuyển đơn điệu để khóa phần thặng dư trước nguy cơ đảo pha hồi quy.

## 2. Cơ chế 3 pha với Hysteresis (Chống dời SL sớm)

### Pha I — Vùng tiếp tục giữ ($M_t < r_{\text{BE}} = 1.2$)
- Tham số `single_be_trigger_r = 1.2` (offset `0x38` trong `.bin`).
- Giữ cố định $\text{SL}_0$. Theo lý thuyết phân phối thoát (First-Passage Time), dời SL về $0$ trước khi $M_t \ge 1.0\text{–}1.2$ cắt đứt phần lớn các quỹ đạo thắng có độ rung lắc bình thường.

### Pha II — Khóa ngưỡng hòa vốn có đệm ma sát ($1.2 \le M_t < 2.0$)
- Kích hoạt bit `EXEC_BE_ARMED` (bit `32` trong `GateRegister`).
- Đặt mức SL mới theo `single_be_lock_r = 0.1` (offset `0x3C`):

$$P_{\text{SL, BE}} = P_{\text{entry}} + \text{dir} \cdot \left(0.1 \cdot \Delta_{\text{SL}, 0}\right)$$

Phần đệm $+0.1R$ bù đắp cho spread + commission + trượt giá tối thiểu khi khớp lệnh dừng.

### Pha III — Chandelier / Kalman Ratchet Trailing ($M_t \ge 2.0$)
- Kích hoạt bit `EXEC_TRAIL_ACTIVE` (bit `33` trong `GateRegister`).
- Biên dừng động là hàm bao lồi đơn điệu (monotone ratchet) kết hợp cực trị cấu trúc, Garman–Klass volatility và biên giá hợp lý Kalman $\hat{p}_t$:

$$P_{\text{trail}, t}^{\text{long}} = \max\Big(P_{\text{SL}, t-1},\ \max_{i \in [t-5, t]} \text{High}_i - k_{\text{ch}} \cdot \max(\text{ATR}_{14}, \hat{\sigma}_{\text{price}, t}),\ \hat{p}_t - 0.5 \cdot \text{ATR}_{14}\Big)$$

## 3. Bộ đệm chống nhiễu chỉnh sửa (Deadband Step Constraint)
Để tránh vi phạm giới hạn `TRADE_RETCODE_TOO_MANY_REQUESTS` trên server MT5, chỉ gọi `PositionModify()` khi bước cải thiện vượt qua **deadband** $\delta_{\min} = \max(0.1 \cdot \text{ATR}_{14},\ 2 \cdot \text{StopsLevel})$ và thỏa mãn điều kiện không nằm trong `SYMBOL_TRADE_FREEZE_LEVEL`.
