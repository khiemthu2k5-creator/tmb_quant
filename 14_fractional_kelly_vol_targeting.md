# 14. Bài Toán Merton Liên Tục, Fractional Kelly & EWMA Volatility Targeting

## 1. Dẫn xuất từ Bài toán Danh mục Tối ưu Merton (Merton's Portfolio Problem)
Xét nhà đầu tư sở hữu hàm hữu dụng CRRA $U(W) = \frac{W^{1-\gamma}}{1-\gamma}$ phân bổ tỷ trọng $\pi_t$ vào tài sản rủi ro $dP_t/P_t = \mu\,dt + \sigma\,dW_t$ và phần còn lại vào tài sản phi rủi ro lãi suất $r_f$. Phương trình HJB cho hàm giá trị $J(W, t) = \sup_\pi \mathbb{E}_t[U(W_T)]$ cho nghiệm tối ưu đóng (Merton 1969):

$$\pi_t^* = \frac{\mu - r_f}{\gamma\,\sigma^2}$$

Trường hợp log-utility ($\gamma = 1$, tối đa hóa tốc độ tăng trưởng hình học kỳ vọng $\mathbb{E}[\ln W_T]$) chính là **tiêu chuẩn Kelly liên tục**:

$$f^* = \frac{\mu - r_f}{\sigma^2}$$

## 2. Đường cong tăng trưởng parabol & Chứng minh ưu thế Quarter-Kelly
Với tỷ trọng phân bổ $f$, tốc độ tăng trưởng logarit kỳ vọng (Geometric Growth Rate) là một hàm parabol lõm theo $f$:

$$g(f) = r_f + f(\mu - r_f) - \frac{1}{2}f^2\sigma^2$$

Đặt $f = c \cdot f^*$ với $c \in (0, 1]$ (**Fractional Kelly**, mặc định `kelly_fraction = 0.25` tại offset `0x30` trong `.bin`):
- Tỷ lệ tăng trưởng giữ được:

$$\frac{g(c f^*) - r_f}{g(f^*) - r_f} = 2c - c^2$$

- Trong khi **phương sai lợi suất** giảm theo $c^2$:

| Hệ số Kelly ($c$) | Tăng trưởng kỳ vọng giữ lại ($2c - c^2$) | Phương sai danh mục ($c^2$) | Xác suất chạm mức sụt giảm $D$ ($D^{2/c - 1}$) |
|---|---|---|---|
| $c = 1.00$ (Full Kelly) | $100.0\%$ | $100.0\%$ | $D^1$ (rất cao, dễ sốc vốn) |
| $c = 0.50$ (Half Kelly) | $75.0\%$ | $25.0\%$ | $D^3$ (giảm mạnh) |
| **$c = 0.25$ (Quarter Kelly)** | **$43.75\%$** | **$6.25\%$** | **$D^7$ (triệt tiêu biến động dư thừa)** |

Với $c = 0.25$, ta giảm tới **$93.75\%$ phương sai danh mục** và thu nhỏ xác suất drawdown $50\%$ từ $50\%$ (Full Kelly) xuống $0.5^7 \approx 0.78\%$ (trong mô hình lý tưởng không bước nhảy), giúp chống lại sai số ước lượng $\hat{\mu}, \hat{\sigma}$.

## 3. EWMA Volatility Targeting (`ewma_lambda = 0.94`)
Phương sai có điều kiện theo mô hình EWMA (tương đương $\text{IGARCH}(1,1)$ không hằng số chặn):

$$\sigma_{\text{bar}, t}^2 = \lambda \sigma_{\text{bar}, t-1}^2 + (1 - \lambda) r_{t-1}^2, \qquad \sigma_{\text{ann}, t} = \sigma_{\text{bar}, t}\sqrt{N_{\text{bars/year}}}$$

Hệ số điều tiết khối lượng hướng về mục tiêu biến động năm `target_ann_vol = 0.15` (`0x2C`):

$$w_{\text{vol}, t} = \text{clamp}\left(\frac{\sigma_{\text{target}}}{\sigma_{\text{ann}, t}},\ 0.35,\ 1.50\right)$$

Khối lượng vào lệnh cuối cùng cho Engine A là phép nhân có trần chặn:

$$q_A = \text{NormalizeLot}\left(\frac{E_t \cdot \min\big(f_{\text{used}} w_{\text{vol}, t},\ \text{RiskCap}_A\big)}{(\Delta_{\text{SL}}/\text{tickSize}) \cdot \text{tickValue}}\right)$$
