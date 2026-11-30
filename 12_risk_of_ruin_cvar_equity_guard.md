# 12. Lý Thuyết Giá Trị Cực Biên (EVT), Rockafellar–Uryasev CVaR & Bất Đẳng Thức Lundberg

## 1. Đo lường rủi ro nhất quán: Convex $\text{CVaR}_\alpha$ (Rockafellar–Uryasev)
Value at Risk ($\text{VaR}_\alpha$) không thỏa mãn tính chất **cộng dưới (sub-additivity)** nên không phải thước đo rủi ro nhất quán (coherent risk measure) cho danh mục đa tầng DCA. Hệ thống đánh giá rủi ro theo **Conditional Value at Risk ($\text{CVaR}_\alpha$)** thông qua bài toán tối ưu lồi của Rockafellar–Uryasev (2000):

$$\text{CVaR}_\alpha(L) = \min_{\zeta \in \mathbb{R}} \left\{ \zeta + \frac{1}{1 - \alpha}\mathbb{E}\Big[(L - \zeta)^+\Big] \right\}, \qquad (x)^+ = \max(x, 0)$$

Với $\alpha = 0.99$, $\text{CVaR}_{99\%}$ đại diện cho kỳ vọng tổn thất có điều kiện trong $1\%$ kịch bản đuôi tồi tệ nhất.

## 2. Mô hình hóa đuôi dày bằng Extreme Value Theory (Peaks-Over-Threshold)
Theo **Định lý Pickands–Balkema–de Haan**, phân phối vượt ngưỡng $y = L - u$ (với ngưỡng $u$ đủ lớn) hội tụ về **Phân phối Pareto Tổng quát (Generalized Pareto Distribution — GPD)**:

$$G_{\xi, \beta}(y) = 1 - \left(1 + \frac{\xi y}{\beta}\right)^{-1/\xi}, \qquad y \ge 0$$

Từ tham số hình dạng $\xi$ và tỷ lệ $\beta$ ước lượng từ dữ liệu lịch sử `XAUUSD`, tính trực tiếp biểu thức đóng cho $\text{CVaR}_\alpha$:

$$\text{VaR}_\alpha = u + \frac{\beta}{\xi}\left[\left(\frac{N}{N_u}(1 - \alpha)\right)^{-\xi} - 1\right], \qquad \text{CVaR}_\alpha = \frac{\text{VaR}_\alpha}{1 - \xi} + \frac{\beta - \xi u}{1 - \xi}$$

## 3. Bất đẳng thức Cramér–Lundberg cho giới hạn xác suất phá sản
Trong mô hình rủi ro tích lũy với vốn dự trữ $u = \text{HardCutUSD} = 0.12 \cdot E_0$, hệ số điều chỉnh Lundberg $R_{\text{adj}} > 0$ là nghiệm dương duy nhất của phương trình $\mathbb{E}[e^{R_{\text{adj}} \cdot (\text{Loss}_i - \text{Gain}_i)}] = 1$. Khi đó, xác suất chạm rào tổn thất tối đa $\psi(u)$ bị chặn trên theo hàm mũ:

$$\psi(u) \le e^{-R_{\text{adj}}\,u}$$

## 4. Ràng buộc đóng tính số tầng khả dụng ($K_{\text{eff}}$) & Margin Guard
Tại thời điểm mở chu kỳ DCA mới với ngân sách $L_{\max} = \frac{\text{hard\_equity\_cut\_pct}}{100} \cdot E_t$ (`12.0%` tại `0x58`):
- Khối lượng cơ sở $q_{\text{base}}$ phải thỏa điều kiện tồn tại đủ $K = 5$ tầng trong quãng giá $\Delta P_{\text{survive}}$:

$$\sum_{k=0}^{K-1} q_k \cdot \text{TickValPerDollar} \cdot \left(P_{\text{entry}, k} - P_{\text{cut}}\right) \le L_{\max}$$

- Nếu vốn quá nhỏ khiến ngay cả với $q_{\text{base}} = 0.01$ lot mà bất đẳng thức bị vi phạm khi $K = 5$, hệ thống giải ngược số tầng hiệu dụng tối đa $K_{\text{eff}} < 5$ để giữ đúng rào $L_{\max}$.
- Đồng thời kiểm tra bit `GATE_MARGIN_OK` (bit `4`): $\text{MarginLevel}_{\text{proj}} \ge 500\%$.
