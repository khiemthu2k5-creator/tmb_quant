# 04. Quy Ước Ký Hiệu Giải Tích Ngẫu Nhiên, Đại Số & MT5

## 1. Ký hiệu Lý thuyết Độ đo & Giải tích Ngẫu nhiên
| Ký hiệu | Định nghĩa | Ghi chú triển khai |
|---|---|---|
| $(\Omega, \mathcal{F}, \{\mathcal{F}_t\}, \mathbb{P})$ | Không gian xác suất lọc tự nhiên | $\mathcal{F}_t$: toàn bộ thông tin tick/OHLC tới $t$ |
| $\mathbb{Q}$ | Độ đo xác suất trung lập rủi ro (Martingale) | Dùng để chứng minh giới hạn No-Arbitrage |
| $W_t,\ B_t^H$ | Chuyển động Brown chuẩn & phân thứ Hurst $H$ | $H=0.5 \implies B_t^{0.5} = W_t$ |
| $\tilde{N}(dt, dz)$ | Độ đo nhảy Poisson bù | Mô hình hóa cú sốc tin tức / flash crash |
| $r_t = \ln(P_t/P_{t-1})$ | Log-return liên tục rời rạc theo bar | Tính trên giá mid hoặc Close đã đóng |
| $\mathcal{L}$ | Toán tử vi phân sinh (Infinitesimal Generator) | Dùng trong phương trình HJB và Fokker–Planck |

## 2. Ký hiệu Không gian Trạng thái, HMM & Thông tin
| Ký hiệu | Miền giá trị | Định nghĩa |
|---|---|---|
| $\mathbf{x}_t \in \mathbb{R}^2$ | $[p_t,\ v_t]^T$ | Vector trạng thái vị trí và vận tốc Kalman |
| $\mathbf{P}_{t\|t} \in \mathbb{R}^{2\times 2}$ | Đối xứng xác định dương | Ma trận hiệp phương sai sai số ước lượng |
| $S_t = \mathbf{H}\mathbf{P}_{t\|t-1}\mathbf{H}^T + R$ | $> 0$ | Innovation Variance (sai số dự báo 1 bước) |
| $\chi^2_{\text{NIS}, t} = e_t^2 / S_t$ | $\ge 0$ | Normalized Innovation Squared (khoảng cách Mahalanobis) |
| $\alpha_t(j) = P(S_t = j \mid \mathcal{F}_t)$ | $[0, 1]$ | Xác suất lọc HMM ở chế độ $j$ |
| $H_{\text{ent}},\ D_{\text{KL}}(P\|Q)$ | $\ge 0$ (nats) | Shannon Entropy và Phân kỳ Kullback–Leibler |
| $\theta,\ t_{1/2} = \ln(2)/\theta$ | $\theta > 0$, bars | Tốc độ hồi quy và chu kỳ bán rã Ornstein–Uhlenbeck |

## 3. Quy ước chuẩn hóa giao dịch trên MetaTrader 5 (`XAUUSD`)
- **Tick-Size & Tick-Value Normalization:** Mọi tính toán khoảng cách đều quy về chênh lệch giá thực $\Delta P$, chỉ chuyển đổi sang khối lượng thông qua hàm broker:

$$q_{\text{raw}} = \frac{\text{RiskUSD}}{\left(\dfrac{\Delta P}{\text{SYMBOL\_TRADE\_TICK\_SIZE}}\right) \cdot \text{SYMBOL\_TRADE\_TICK\_VALUE}}$$

- **Rounding & Volume Step Clamping:**

$$q_{\text{norm}} = \text{clamp}\left(\left\lfloor \frac{q_{\text{raw}}}{\Delta q_{\text{step}}} \right\rfloor \cdot \Delta q_{\text{step}},\ q_{\min},\ q_{\max}\right)$$

- **Non-Repaint Guarantee:** Dữ liệu đa khung (HTF) truy vấn ở shift `[1]` (bar đã đóng). Các ước lượng Kalman, Hurst, OU, EWMA chỉ cập nhật trên sự kiện đóng bar (`OnNewBar()`), trong khi bảo vệ vốn (`HardEquityCut`, `SkewedTP`, `Trailing`) giám sát ở tầng tick (`OnTick()`).
- **Order Tagging:** Magic Number cố định `20261128` (`0x01352908`); comment `QM5H_A_L`/`S` cho Engine A và `QM5H_B_L{k}`/`S{k}` cho tầng $k$ của Engine B.
