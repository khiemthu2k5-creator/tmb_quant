# 02. Định Lý Không Tồn Tại "100% Win": Martingale, Độ Lệch Phân Phối & CRRA Utility

## 1. Chứng minh phản chứng dưới giả định Không Arbitrage & Phương sai hữu hạn
Giả sử tồn tại chiến lược tự tài trợ $V_t$ giao dịch trên thị trường hoàn chỉnh không cơ hội chênh lệch giá (No Free Lunch with Vanishing Risk — NFLVR). Theo **Định lý Cơ bản thứ nhất của Định giá Tài sản (FTAP)**, tồn tại ít nhất một độ đo xác suất tương đương $\mathbb{Q} \sim \mathbb{P}$ sao cho quá trình tài sản chiết khấu $\tilde{V}_t$ là một **$\mathbb{Q}$-Martingale cục bộ**:

$$\mathbb{E}^{\mathbb{Q}}[V_T \mid \mathcal{F}_t] = V_t$$

Nếu một chiến lược có $\mathbb{P}(V_T > V_0) = 1$ (tức thắng $100\%$ với lợi nhuận dương chắc chắn trên mọi quỹ đạo mẫu $\omega \in \Omega$) trong khi chi phí đầu tư ban đầu bằng $0$ hoặc vốn hữu hạn không có khả năng âm:
- Do $\mathbb{Q} \sim \mathbb{P}$ (cùng tập hợp xác suất bằng $0$), ta suy ra $\mathbb{Q}(V_T > V_0) = 1 \implies \mathbb{E}^{\mathbb{Q}}[V_T] > V_0$, **mâu thuẫn trực tiếp với tính chất Martingale** ($\mathbb{E}^{\mathbb{Q}}[V_T] = V_0$).
- Nếu cố tình giữ lỗ cho đến khi hồi vốn bằng thời gian dừng $\tau = \inf\{t > 0 : V_t = V_0 + \epsilon\}$ (như DCA/Martingale không SL), theo **Định lý Dừng Tùy Chọn Doob (Doob's Optional Stopping Theorem)**, điều kiện để $\mathbb{E}[V_\tau] = V_0$ đòi hỏi quá trình phải **khả tích đều (uniformly integrable)**. Thực tế với vốn hữu hạn $B < \infty$, người giao dịch bị chặn bởi rào hấp thụ phá sản tại $V_t = 0$ trước khi đạt $V_0 + \epsilon$.

## 2. Xác suất hấp thụ chính xác trong bài toán Gambler's Ruin (DCA không cắt lỗ)
Mô hình hóa chuỗi bước giá bất lợi là bước đi ngẫu nhiên có xác suất tiến một bước (lỗ thêm) là $q$ và lùi một bước là $p = 1 - q$, với vốn quy đổi thành $N$ đơn vị và mục tiêu chốt lời nhỏ $a$ đơn vị:

$$P_{\text{ruin}} = \begin{cases} \dfrac{(q/p)^N - (q/p)^{N+a}}{1 - (q/p)^{N+a}} & \text{nếu } p \neq q \\[8pt] \dfrac{a}{N + a} & \text{nếu } p = q = 0.5 \end{cases}$$

Với Martingale $2\times$ qua $K$ tầng, mức cược tích lũy là $2^K - 1$. Dù $P_{\text{win}} = 1 - P_{\text{ruin}}$ tiến gần $1$, khi kỳ vọng độ lớn lỗ đuôi là $\mathbb{E}[L \mid \text{ruin}] \sim \text{Toàn bộ } N$, ta luôn có bất đẳng thức bảo toàn dưới độ đo công bằng:

$$(1 - P_{\text{ruin}}) \cdot a - P_{\text{ruin}} \cdot N = 0$$

Tức là **tăng Win-rate bằng cách nhồi lệnh không hề tạo ra Alpha** — nó chỉ nén xác suất thua vào vùng đuôi có biên độ thảm họa (Skewness $\gamma_3 \ll 0$, Kurtosis $\gamma_4 \gg 3$).

## 3. Tối ưu hóa Hàm Hữu Dụng CRRA (Constant Relative Risk Aversion)
Một nhà đầu tư định lượng tối đa hóa kỳ vọng hữu dụng bậc $\gamma > 1$ (hoặc $\gamma = 1 \implies \ln W$, tiêu chuẩn Kelly):

$$U(W) = \frac{W^{1 - \gamma}}{1 - \gamma}$$

Khai triển Taylor bậc 4 quanh kỳ vọng $\mu_W$ cho thấy hữu dụng phụ thuộc trực tiếp vào **bốn mô-men của phân phối lợi suất**:

$$\mathbb{E}[U(W)] \approx U(\mu_W) + \frac{1}{2}U''(\mu_W)\sigma^2 + \frac{1}{6}U'''(\mu_W)\mu_3 + \frac{1}{24}U^{(4)}(\mu_W)\mu_4$$

Vì $U'' < 0$, $U''' > 0$ và $U^{(4)} < 0$ với hàm CRRA:
- Nhà đầu tư ghét rủi ro **ưa thích Positive Skewness ($\mu_3 > 0$)** — đặc trưng của **Engine A**.
- Nhà đầu tư **ghét Negative Skewness ($\mu_3 < 0$) và Excess Kurtosis ($\mu_4$ lớn)** — điểm yếu cố hữu của **DCA thuần túy**.

## 4. Kết luận thiết kế cho `QM5H`
1. **Engine A** đóng góp phần đuôi phải dương ($\gamma_3 > 0$) khi thị trường có quán tính Hurst $H > 0.55$.
2. **Engine B** chỉ khai thác phần lợi suất trung bình dương thực sự khi có **bằng chứng Mean-Reversion ($H < 0.45$, OU $\hat{\theta} > 0$)**, đồng thời cắt cụt đuôi trái bằng **Hard Equity Cut** để chặn $\mu_4$ không nổ vô hạn.
