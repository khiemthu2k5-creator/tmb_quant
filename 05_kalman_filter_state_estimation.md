# 05. Không Gian Trạng Thái Kalman–Bucy, Phương Trình Riccati & Cập Nhật Joseph

## 1. Hệ phương trình liên tục – rời rạc (Continuous-Discrete State Space)
Trong mô hình động lượng bậc 2, giá hợp lý ẩn $p_t$ và vận tốc xu hướng $v_t$ tuân theo hệ phương trình vi phân ngẫu nhiên tuyến tính:

$$dp_t = v_t\,dt, \qquad dv_t = -\kappa v_t\,dt + \sigma_v\,dW_t$$

Khi rời rạc hóa theo bước nến $\Delta t = 1$ (với giới hạn trôi tự do $\kappa \to 0$ trên khung ngắn hạn), ta thu được hệ rời rạc:

$$\mathbf{x}_t = \mathbf{F}\mathbf{x}_{t-1} + \mathbf{w}_t, \quad \mathbf{F} = \begin{bmatrix} 1 & 1 \\ 0 & 1 \end{bmatrix}, \quad \mathbf{Q} = \begin{bmatrix} q_{\text{pos}} & 0 \\ 0 & q_{\text{vel}} \end{bmatrix}$$

$$y_t = \mathbf{H}\mathbf{x}_t + \nu_t, \quad \mathbf{H} = \begin{bmatrix} 1 & 0 \end{bmatrix}, \quad \nu_t \sim \mathcal{N}(0, R)$$

*(Tham số chuẩn trong [xauusd_hybrid_v1.bin](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/xauusd_hybrid_v1.bin): $q_{\text{pos}} = 0.01$, $q_{\text{vel}} = 0.001$, $R = 0.50$, có thể chạy trực tiếp trên log-price $y_t = \ln P_t$ để bất biến tỷ lệ).*

## 2. Phương trình Riccati rời rạc & Ổn định số dạng Joseph (Joseph-Form Update)
Trong các phiên bản Kalman sơ khai, công thức rút gọn $\mathbf{P}_{t|t} = (\mathbf{I} - \mathbf{K}_t\mathbf{H})\mathbf{P}_{t|t-1}$ có thể mất tính **đối xứng xác định dương (SPD)** do sai số làm tròn dấu phẩy động IEEE-754 khi chạy dài ngày trên VPS.

Do đó, `QM5H` sử dụng **phương trình cập nhật hiệp phương sai dạng Joseph** (luôn đảm bảo $\mathbf{P}_{t|t} \succ 0$):

1. **Bước tiên đoán (Time Update):**

$$\hat{\mathbf{x}}_{t|t-1} = \mathbf{F}\hat{\mathbf{x}}_{t-1|t-1}, \qquad \mathbf{P}_{t|t-1} = \mathbf{F}\mathbf{P}_{t-1|t-1}\mathbf{F}^T + \mathbf{Q}$$

2. **Tính Innovation, Mahalanobis NIS & Kalman Gain:**

$$e_t = y_t - \mathbf{H}\hat{\mathbf{x}}_{t|t-1}, \qquad S_t = \mathbf{H}\mathbf{P}_{t|t-1}\mathbf{H}^T + R$$

$$\mathbf{K}_t = \mathbf{P}_{t|t-1}\mathbf{H}^T S_t^{-1}$$

3. **Bước cập nhật (Joseph Stabilized Measurement Update):**

$$\hat{\mathbf{x}}_{t|t} = \hat{\mathbf{x}}_{t|t-1} + \mathbf{K}_t e_t$$

$$\mathbf{P}_{t|t} = (\mathbf{I} - \mathbf{K}_t\mathbf{H})\mathbf{P}_{t|t-1}(\mathbf{I} - \mathbf{K}_t\mathbf{H})^T + \mathbf{K}_t R \mathbf{K}_t^T$$

Ở trạng thái dừng ($t \to \infty$), $\mathbf{P}_{t|t-1}$ hội tụ về nghiệm duy nhất $\mathbf{P}_\infty$ của **Phương trình Riccati Đại số Rời rạc (DARE)**:

$$\mathbf{P}_\infty = \mathbf{F}\left[\mathbf{P}_\infty - \mathbf{P}_\infty \mathbf{H}^T (\mathbf{H}\mathbf{P}_\infty \mathbf{H}^T + R)^{-1}\mathbf{H}\mathbf{P}_\infty\right]\mathbf{F}^T + \mathbf{Q}$$

## 3. Bộ lọc ngoại lai Mahalanobis (NIS $\chi^2$ Chi-Square Gate)
Trước khi cho phép Innovation $e_t$ cập nhật làm lệch trạng thái xu hướng khi gặp râu nến lỗi giá (bad tick), tính thống kê **Normalized Innovation Squared (NIS)**:

$$\chi^2_{\text{NIS}, t} = e_t^T S_t^{-1} e_t = \frac{e_t^2}{S_t} \sim \chi^2_1$$

Nếu $\chi^2_{\text{NIS}, t} > 10.83$ (tương ứng phân vị $99.9\%$ của phân phối $\chi^2$ với 1 bậc tự do), tick/bar đó bị đánh dấu là xung nhảy dị thường (**Innovation Gating**): hệ số quan sát được tạm thời khuếch đại $R_{\text{eff}} = R \cdot (\chi^2_{\text{NIS}, t} / 10.83)$ để bộ lọc không bị giật giả.

## 4. Các đại lượng đặc trưng trích xuất
- **Normalized Trend Velocity ($\tilde{v}_t$, Feature ID `0x02`):**

$$\tilde{v}_t = \frac{\hat{v}_{t|t}}{\sqrt{\mathbf{P}_{t|t}[1][1] + \varepsilon}}$$

- **Kalman Signal-to-Noise Ratio ($\text{SNR}_t$):**

$$\text{SNR}_t = \frac{\hat{v}_{t|t}^2}{\mathbf{P}_{t|t}[1][1]}$$
