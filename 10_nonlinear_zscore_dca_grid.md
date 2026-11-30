# 10. Lưới Z-Score Phi Tuyến, Mật Độ Fokker–Planck & Thời Gian Chạm Biên

## 1. Phương trình Fokker–Planck cho xác suất phân phối đuôi
Xét mật độ xác suất chuyển tiếp $p(x, t)$ của quá trình OU $dX_t = -\theta(X_t - \mu)\,dt + \sigma\,dW_t$. Nó thỏa mãn **phương trình đạo hàm riêng Fokker–Planck (Kolmogorov Forward PDE)**:

$$\frac{\partial p(x,t)}{\partial t} = \frac{\partial}{\partial x}\Big[\theta(x - \mu)\,p(x,t)\Big] + \frac{\sigma^2}{2}\frac{\partial^2 p(x,t)}{\partial x^2}$$

Nghiệm dừng ($\partial_t p = 0$) cho chuẩn hóa **Z-Score dừng** $Z_t = (X_t - \hat{\mu}) / \hat{\sigma}_\infty$ (hoặc $\hat{\sigma}_{\text{dev}, t}$ với chặn dưới $0.5 \cdot \text{ATR}_{14}$):

$$p_\infty(z) = \frac{1}{\sqrt{2\pi}} e^{-z^2 / 2}$$

Điều này giải thích về mặt toán học vì sao tại các tầng Z-score cực trị ($|Z_t| \ge 2.5$), xác suất để một quá trình OU **thực sự dừng** tiếp tục đi xa hơn giảm theo hàm mũ $e^{-z^2/2}$ — miễn là giả định hồi quy về trung bình chưa bị phá vỡ.

## 2. Hàm giãn tầng lồi (Convex Grid Spacing) $Z_{\text{req}}(k)$
Để tối thiểu hóa phương sai giá vốn bình quân khi xảy ra cụm biến động (volatility burst), các ngưỡng kích hoạt tầng $k \in \{0, \dots, K-1\}$ ($K = 5$ tại `0x60`) tuân theo hàm giãn lồi chuẩn hóa từ `dca_z_entry = 1.75` (`0x48`) và `dca_z_step = 0.75` (`0x4C`):

$$Z_{\text{req}}(k) = Z_{\text{entry}} + Z_{\text{step}} \cdot k^{1.15}$$

| Tầng $k$ | Ngưỡng $Z_{\text{req}}(k)$ | Xác suất vượt đuôi dừng $P(Z < -Z_{\text{req}})$ | Bước cải thiện giá tối thiểu |
|---|---|---|---|
| $k = 0$ | $1.75$ | $4.01 \times 10^{-2}$ | Điểm khởi tạo rổ |
| $k = 1$ | $2.50$ | $6.21 \times 10^{-3}$ | $\Delta P \ge \max(0.75\sigma,\ 0.8\cdot\text{ATR})$ |
| $k = 2$ | $3.41$ | $3.25 \times 10^{-4}$ | $\Delta P \ge \max(0.91\sigma,\ 1.0\cdot\text{ATR})$ |
| $k = 3$ | $4.40$ | $5.41 \times 10^{-6}$ | $\Delta P \ge \max(0.99\sigma,\ 1.2\cdot\text{ATR})$ |
| $k = 4$ | $5.44$ | $2.66 \times 10^{-8}$ | $\Delta P \ge \max(1.04\sigma,\ 1.5\cdot\text{ATR})$ |

> [!NOTE]
> Xác suất đuôi nhỏ hơn $10^{-5}$ ở $k=3, 4$ chỉ đúng **khi thị trường còn nằm trong chế độ Gaussian OU**. Thực tế phân phối lợi suất tài chính có đuôi dày (Fat-Tailed / Lévy Jumps); vì vậy, việc giá xuyên nhanh qua $k=2, 3$ chính là dấu hiệu thực nghiệm cho thấy giả định OU đã bị phá vỡ $\implies$ kích hoạt đóng băng hoặc Hard Equity Cut chứ không tin mù quáng vào phân phối chuẩn.

## 3. Tính ổn định Lyapunov của điều kiện đóng băng (`ARB_RECOVERY_FREEZE`)
Định nghĩa hàm thế năng rủi ro rổ $V(n, H_t) = n^2 \cdot \max(0,\ H_t - 0.50)$. Khi $H_t$ tăng vượt $0.60$, tốc độ tăng rủi ro $\dot{V} > 0$ mất tính ổn định Lyapunov; hệ thống bật bit `19` (`ARB_RECOVERY_FREEZE`) ép tốc độ mở tầng $\frac{dn}{dt} = 0$, khóa chặt biên trên phơi nhiễm.
