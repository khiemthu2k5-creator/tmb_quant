# 21. Kiểm Định Chống Quá Khớp: CPCV, PBO, Circular Block Bootstrap & Deflated Sharpe

## 1. Tại sao Backtest truyền thống tạo ra Alpha giả?
Khi thử nghiệm $M$ tổ hợp tham số trên cùng một tập dữ liệu hữu hạn, ngay cả một hệ thống hoàn toàn ngẫu nhiên (Zero-Alpha Strategy) cũng tạo ra bộ tham số có Sharpe Ratio dương nhờ khai thác nhiễu ngẫu nhiên (**Multiple Testing / Selection Bias**).

## 2. Combinatorial Purged Cross-Validation (CPCV) & Xác suất Quá khớp (PBO)
Áp dụng phương pháp của Bailey, Borwein, López de Prado & Zhu:
1. Chia chuỗi thời gian thành $S = 16$ khối bằng nhau, tạo $\binom{S}{S/2}$ tổ hợp chia Train/Test (có **Purging** loại bỏ các quan sát chồng lấn và **Embargo** cách ly trễ tự tương quan giữa ranh giới Train và Test).
2. Với mỗi cặp chia $c$, chọn cấu hình tốt nhất trên tập Train ($n^*$), đo thứ hạng phân vị tương đối $\bar{\omega}_c \in (0, 1)$ của chính cấu hình đó trên tập Test ngoài mẫu (OOS), rồi tính logit:

$$\lambda_c = \ln\left(\frac{\bar{\omega}_c}{1 - \bar{\omega}_c}\right)$$

3. **Probability of Backtest Overfitting (PBO)** là xác suất bộ tham số tốt nhất In-Sample rơi xuống dưới trung vị ngoài mẫu:

$$\text{PBO} = P(\lambda_c \le 0)$$

Yêu cầu nghiêm ngặt để công bố hoặc đưa vào forward test: **$\text{PBO} < 0.25$**.

## 3. Circular Block Bootstrap (5,000 quỹ đạo Monte Carlo)
Bảo toàn cấu trúc tự tương quan cụm của chuỗi lệnh DCA/Trend bằng cách lấy mẫu có hoàn lại các khối độ dài $b = 10$ giao dịch nối vòng (Circular Block Bootstrap) qua $5,000$ lần mô phỏng:
- Đo phân vị **$\text{MaxDD}_{95\%}$**, **$\text{MaxDD}_{99\%}$** và **$\text{CVaR}_{99\%}$** trên đường cong vốn mô phỏng.
- Kiểm tra tỷ lệ số quỹ đạo chạm rào `hard_equity_cut_pct = 12%`.

## 4. Deflated Sharpe Ratio (DSR)
Hiệu chỉnh Sharpe Ratio quan sát $\widehat{\text{SR}}$ với kỳ vọng cực đại của $M$ phép thử độc lập (sử dụng hằng số Euler–Mascheroni $\gamma_{\text{EM}} \approx 0.57721566$) và sai lệch phân phối $(\hat{\gamma}_3, \hat{\gamma}_4)$:

$$\text{SR}_0 = \sqrt{\text{Var}[\{\text{SR}_m\}]} \left[(1 - \gamma_{\text{EM}})\,\Phi^{-1}\left(1 - \frac{1}{M}\right) + \gamma_{\text{EM}}\,\Phi^{-1}\left(1 - \frac{1}{M e}\right)\right]$$

$$\text{DSR} = \Phi\left(\frac{(\widehat{\text{SR}} - \text{SR}_0)\sqrt{T - 1}}{\sqrt{1 - \hat{\gamma}_3 \widehat{\text{SR}} + \frac{\hat{\gamma}_4 - 1}{4}\widehat{\text{SR}}^2}}\right) \ge 0.95$$

Ngoài ra, mọi chạy thử trên MT5 Strategy Tester bắt buộc dùng **Every tick based on real ticks** kèm mô phỏng trễ $50\text{–}150\text{ ms}$ và phí commission/swap thật.
