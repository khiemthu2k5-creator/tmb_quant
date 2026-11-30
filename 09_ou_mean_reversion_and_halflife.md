# 09. Quá Trình Ornstein–Uhlenbeck: Bổ Đề Itô, MLE & Kiểm Định Dừng ADF (Engine B)

## 1. Giải tích nghiệm chính xác bằng Bổ đề Itô (Itô's Lemma)
Độ lệch giá quanh trạng thái cân bằng Kalman $X_t = P_t - \hat{p}_t$ được giả định tuân theo phương trình vi phân ngẫu nhiên **Ornstein–Uhlenbeck (OU)**:

$$dX_t = \theta (\mu - X_t)\,dt + \sigma\,dW_t, \qquad \theta > 0$$

Xét hàm biến đổi $f(X_t, t) = X_t e^{\theta t}$. Áp dụng **Bổ đề Itô**:

$$df(X_t, t) = \theta e^{\theta t} X_t\,dt + e^{\theta t}\,dX_t = \theta \mu e^{\theta t}\,dt + \sigma e^{\theta t}\,dW_t$$

Tích phân hai vế từ $0$ đến $t$ cho nghiệm tường minh dạng Gauss:

$$X_t = X_0 e^{-\theta t} + \mu\left(1 - e^{-\theta t}\right) + \sigma \int_0^t e^{-\theta(t-s)}\,dW_s$$

Từ tính chất đẳng cự Itô (Itô Isometry), phân phối chuyển tiếp có điều kiện theo bước rời rạc $\Delta t = 1$ bar là:

$$X_{t+\Delta t} \mid X_t \sim \mathcal{N}\left(X_t e^{-\theta \Delta t} + \mu(1 - e^{-\theta \Delta t}),\ \frac{\sigma^2}{2\theta}\left(1 - e^{-2\theta \Delta t}\right)\right)$$

Khi $t \to \infty$, quá trình hội tụ về **phân phối dừng (stationary distribution)**:

$$X_\infty \sim \mathcal{N}\left(\mu,\ \sigma_\infty^2\right), \qquad \sigma_\infty^2 = \frac{\sigma^2}{2\theta}$$

## 2. Ước lượng Hợp Lý Cực Đại (Maximum Likelihood Estimation — MLE)
Biểu diễn rời rạc tương đương dạng tự hồi quy $X_t = \alpha + b X_{t-1} + \eta_t$ trên cửa sổ trượt $M$ nến ($M = 120$), với $\eta_t \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}(0, \sigma_\eta^2)$.

Các ước lượng MLE đóng dạng (closed-form) cho $(\hat{b}, \hat{\alpha}, \hat{\sigma}_\eta^2)$:

$$\hat{b} = \frac{\sum_{t=1}^M (X_{t-1} - \bar{X}_{-1})(X_t - \bar{X}_0)}{\sum_{t=1}^M (X_{t-1} - \bar{X}_{-1})^2}, \qquad \hat{\alpha} = \bar{X}_0 - \hat{b}\bar{X}_{-1}$$

Từ đó ánh xạ ngược chính xác sang tham số liên tục OU ($\Delta t = 1$):

$$\hat{\theta} = -\ln(\hat{b}), \qquad \hat{\mu} = \frac{\hat{\alpha}}{1 - \hat{b}}, \qquad \hat{\sigma}_{\text{OU}} = \sqrt{\frac{2\hat{\theta}\,\hat{\sigma}_\eta^2}{1 - \hat{b}^2}}$$

## 3. Cổng kiểm định Bán rã & Dickey–Fuller (`OU_HALFLIFE_VALID` — bit 14)
Để ngăn DCA vào lệnh trên một chuỗi không dừng (non-stationary unit root), hệ thống kiểm tra đồng thời 2 điều kiện:
1. **Kiểm định nghiệm đơn vị kiểu Dickey–Fuller (DF t-stat):**
   Trên hồi quy sai phân $\Delta X_t = \alpha + \phi X_{t-1} + \eta_t$ (với $\phi = \hat{b} - 1$), thống kê $t_{\text{DF}} = \hat{\phi} / \text{SE}(\hat{\phi})$ phải thỏa $t_{\text{DF}} < -2.58$ (tức $\hat{b} < 1$ có ý nghĩa thống kê, bác bỏ giả thuyết Random Walk).
2. **Dải Half-Life hợp lệ** (offset `0x40..0x44` trong `.bin`):

$$t_{1/2} = \frac{\ln(2)}{\hat{\theta}} \in [4.0,\ 48.0] \text{ nến}$$
