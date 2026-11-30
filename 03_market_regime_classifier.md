# 03. Bộ Phân Loại Chế Độ: fBm, DFA, Variance Ratio, 2-State HMM & Shannon Entropy

## 1. Động học Fractional Brownian Motion (fBm)
Quá trình chuẩn hóa log-price được mô hình hóa theo fBm $B_H(t)$ với hàm hiệp phương sai:

$$\mathbb{E}[B_H(t)B_H(s)] = \frac{1}{2}\Big(t^{2H} + s^{2H} - |t - s|^{2H}\Big)$$

Tự tương quan của các gia số rời rạc (Fractional Gaussian Noise — fGn) ở độ trễ $k \ge 1$:

$$\rho_H(k) = \frac{1}{2}\Big[(k+1)^{2H} - 2k^{2H} + (k-1)^{2H}\Big]$$

- Khi $H > 0.5$: $\sum_{k=1}^\infty \rho_H(k) = \infty$ (Long-Range Dependence — xu hướng tự duy trì).
- Khi $H < 0.5$: $\rho_H(k) < 0$ với mọi $k \ge 1$ (Anti-persistence — đảo chiều hồi quy về trung bình).

## 2. Ước lượng kép: Rescaled Range ($R/S$) & Detrended Fluctuation Analysis (DFA-1)
Để triệt tiêu sai lệch do xu hướng tuyến tính cục bộ (non-stationarity bias) vốn làm phồng $H_{R/S}$, kết hợp song song **DFA bậc 1**:
1. Tích phân chuỗi log-return đã khử trung bình: $Y(k) = \sum_{i=1}^k (r_i - \bar{r})$.
2. Chia $Y(k)$ thành $M_n = \lfloor N/n \rfloor$ đoạn không chồng lấn độ dài $n$. Trên mỗi đoạn $\nu$, khớp đường xu hướng tuyến tính cục bộ $y_{\nu}(k) = a_\nu k + b_\nu$ bằng OLS.
3. Tính hàm dao động khử xu hướng:

$$F(n) = \sqrt{\frac{1}{M_n \cdot n}\sum_{\nu=1}^{M_n}\sum_{k=1}^{n}\Big(Y_{(\nu-1)n+k} - y_\nu(k)\Big)^2} \propto n^{\alpha_{\text{DFA}}}$$

Hồi quy $\ln F(n)$ theo $\ln n$ trên thang $\{8, 16, 32, 64\}$ cho $\hat{H} = \frac{1}{2}(\hat{H}_{R/S} + \hat{\alpha}_{\text{DFA}})$.

## 3. Kiểm định Lo–MacKinlay Heteroscedastic Variance Ratio ($VR(q)$)
Trong thị trường có phương sai thay đổi (GARCH clustering), dùng thống kê kiểm định $Z^*(q)$ vững với phương sai bất đồng nhất:

$$VR(q) = \frac{\hat{\sigma}_c^2(q)}{\hat{\sigma}_a^2}, \qquad Z^*(q) = \frac{VR(q) - 1}{\sqrt{\hat{\theta}(q)}}$$

Với trọng số bất đồng nhất $\hat{\delta}_j$:

$$\hat{\theta}(q) = \sum_{j=1}^{q-1} \left[\frac{2(q-j)}{q}\right]^2 \hat{\delta}_j, \qquad \hat{\delta}_j = \frac{\sum_{t=j+1}^N (r_t - \bar{r})^2 (r_{t-j} - \bar{r})^2}{\left[\sum_{t=1}^N (r_t - \bar{r})^2\right]^2}$$

## 4. Lọc xác suất chế độ bằng 2-State Hidden Markov Model (HMM Forward Recursion)
Định nghĩa hai trạng thái ẩn $S_t \in \{0: \text{MeanRevert},\ 1: \text{Trend}\}$ với ma trận chuyển tiếp đã hiệu chỉnh offline bằng thuật toán **Baum–Welch (EM)**:

$$\mathbf{A} = \begin{bmatrix} a_{00} & 1 - a_{00} \\ 1 - a_{11} & a_{11} \end{bmatrix}$$

Tại mỗi nến đóng trên MT5, sử dụng vector quan sát hai chiều $\mathbf{o}_t = [VR_t(q),\ |\tilde{v}_t|]^T$ và mật độ phát xạ Gaussian $b_j(\mathbf{o}_t) = \mathcal{N}(\mathbf{o}_t \mid \boldsymbol{\mu}_j, \boldsymbol{\Sigma}_j)$ để cập nhật xác suất hậu nghiệm trực tuyến (Forward Filter, độ phức tạp $O(1)$ mỗi nến):

$$\tilde{\alpha}_t(j) = b_j(\mathbf{o}_t) \sum_{i \in \{0,1\}} \alpha_{t-1}(i) a_{ij}, \qquad P(S_t = j \mid \mathcal{F}_t) = \frac{\tilde{\alpha}_t(j)}{\tilde{\alpha}_t(0) + \tilde{\alpha}_t(1)}$$

## 5. Cổng bất định Shannon Entropy ($H_{\text{ent}}$)
Đo độ bất định của phân phối trạng thái HMM:

$$H_{\text{ent}}(S_t) = -\sum_{j \in \{0,1\}} p_{t,j} \ln p_{t,j} \in [0, \ln 2]$$

Khi $H_{\text{ent}}(S_t)$ cao gần $\ln 2 \approx 0.693$ (tức $p_{t,1} \approx 0.5$), hệ thống rơi vào vùng **mù pha chuyển tiếp** và tự động giữ vị thế phẳng (`FLAT`).

## 6. Bảng quyết định tổng hợp (Regime Gate)

| Điều kiện Hurst/DFA | $VR(q)$ & $Z^*(q)$ | Xác suất HMM & Entropy | Bitmask đầu ra |
|---|---|---|---|
| $\hat{H} > 0.55$ | $VR(q) > 1.05$ | $P(\text{Trend}) > 0.70$, $H_{\text{ent}} < 0.61$ | `REGIME_TREND_PERSISTENT` (bit 8) |
| $\hat{H} < 0.45$ | $VR(q) < 0.95$ | $P(\text{MR}) > 0.70$, $H_{\text{ent}} < 0.61$ | `REGIME_MEAN_REVERT` (bit 9) |
| Bất kỳ điều kiện không đồng thuận | — | Hoặc $H_{\text{ent}} \ge 0.61$ | Khóa mở chu kỳ mới (`FLAT`) |
