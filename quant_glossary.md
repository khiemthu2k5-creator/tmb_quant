# Quantitative Trading Architecture — Terminological Abstract

> Bản tóm lược thuật ngữ đặc tả khung nghiên cứu giao dịch định lượng (Redacted Edition). Toàn bộ cấu trúc ghép nối tín hiệu, ma trận trọng số, tham số hiệu chỉnh và cơ chế thực thi đều được ẩn.

| Pillar | Quantitative Domain | Core Literature Anchors |
| :---: | :--- | :--- |
| 1 | [I. Stochastic Regime Identification & Information Geometry](#i-stochastic-regime-identification--information-geometry) | `Fractional Brownian Motion (Hurst / DFA)` · `Hidden Markov Forward Filtering` · `Lo–MacKinlay Variance Ratio` · `Shannon Entropy & KL Distribution Drift` |
| 2 | [II. Continuous-Discrete State-Space Filtering & Innovation Gating](#ii-continuous-discrete-state-space-filtering--innovation-gating) | `Discrete Algebraic Riccati Equation` · `Joseph-Form Covariance Stabilization` · `Mahalanobis Innovation Gating` |
| 3 | [III. Ergodic Mean-Reversion & Microstructure Toxicity](#iii-ergodic-mean-reversion--microstructure-toxicity) | `Ornstein–Uhlenbeck & Half-Life MLE` · `Augmented Dickey–Fuller Stationarity` · `Roll's Spread · Kyle's Lambda · Amihud Illiquidity` |
| 4 | [IV. Semimartingale Jump Decomposition & Sequential Change-Point](#iv-semimartingale-jump-decomposition--sequential-change-point) | `Barndorff-Nielsen–Shephard Jump Test` · `Lévy Compensated Poisson Measure` · `CUSUM / Page–Hinkley Change-Point` |
| 5 | [V. Stochastic Optimal Control, Geometric Growth & Coherent Tail Risk](#v-stochastic-optimal-control-geometric-growth--coherent-tail-risk) | `HJB / Avellaneda–Stoikov Indifference Control` · `Merton CRRA & Fractional Kelly Scaling` · `Rockafellar–Uryasev CVaR & EVT (GPD)` |
| 6 | [VI. Combinatorial Overfitting Control & Sequential Live Auditing](#vi-combinatorial-overfitting-control--sequential-live-auditing) | `Combinatorial Purged Cross-Validation (CPCV)` · `Deflated Sharpe Ratio (Bailey–López de Prado)` · `Circular Block Bootstrap & Wald SPRT` |

---

### I. Stochastic Regime Identification & Information Geometry
Mô hình hóa động học giá dưới dạng quá trình chuyển pha ẩn (Regime-Switching Semimartingale) kết hợp bộ nhớ dài hạn phân thứ (Long-Range Dependence), suy luận hậu nghiệm qua bộ lọc đệ quy HMM và kiểm soát độ bất định pha bằng Entropy thông tin cùng phân kỳ KL trước sự dịch chuyển phân phối.

$$\alpha_t(j) \propto b_j(\mathbf{o}_t)\sum_i \alpha_{t-1}(i) A_{ij}, \qquad H_{\text{ent}} = -\sum_j p_j \ln p_j$$

**Reference Anchors:** `Fractional Brownian Motion (Hurst / DFA)` · `Hidden Markov Forward Filtering` · `Lo–MacKinlay Variance Ratio` · `Shannon Entropy & KL Distribution Drift`

### II. Continuous-Discrete State-Space Filtering & Innovation Gating
Trích xuất vector trạng thái ẩn và hiệp phương sai sai số trong không gian trạng thái Kalman–Bucy bằng phép cập nhật ổn định số học dạng Joseph (bảo toàn tính xác định dương của phương trình Riccati), tích hợp cổng lọc ngoại lai phi tuyến theo khoảng cách Mahalanobis (NIS).

$$\mathbf{P}_{t|t} = (\mathbf{I} - \mathbf{K}_t\mathbf{H})\mathbf{P}_{t|t-1}(\mathbf{I} - \mathbf{K}_t\mathbf{H})^T + \mathbf{K}_t R \mathbf{K}_t^T, \qquad \chi^2_{\text{NIS}} = e_t^T S_t^{-1} e_t$$

**Reference Anchors:** `Discrete Algebraic Riccati Equation` · `Joseph-Form Covariance Stabilization` · `Mahalanobis Innovation Gating`

### III. Ergodic Mean-Reversion & Microstructure Toxicity
Định lượng tốc độ hội tụ về phân phối dừng trên quá trình khuếch tán Ornstein–Uhlenbeck bằng ước lượng hợp lý cực đại (MLE) và kiểm định bác bỏ nghiệm đơn vị, đồng thời giám sát ma sát thanh khoản và độc tính dòng lệnh (Order Flow Toxicity) ở tầng vi cấu trúc thị trường.

$$dX_t = \theta(\mu - X_t)\,dt + \sigma\,dW_t, \qquad s_{\text{eff}} = 2\sqrt{\max\big(0,-\text{Cov}(\Delta P_t, \Delta P_{t-1})\big)}$$

**Reference Anchors:** `Ornstein–Uhlenbeck & Half-Life MLE` · `Augmented Dickey–Fuller Stationarity` · `Roll's Spread · Kyle's Lambda · Amihud Illiquidity`

### IV. Semimartingale Jump Decomposition & Sequential Change-Point
Phân tách phương sai tích hợp liên tục khỏi thành phần nhảy gián đoạn Lévy bằng tích biến phân lân cận (Realized Bipower Variation), phối hợp thuật toán tích lũy tuần tự phát hiện gãy cấu trúc phương sai tức thời.

$$BV_t = \frac{\pi}{2}\sum_{i=2}^{W}|r_i|\,|r_{i-1}|, \qquad S_t^+ = \max(0,\, S_{t-1}^+ + z_t - k)$$

**Reference Anchors:** `Barndorff-Nielsen–Shephard Jump Test` · `Lévy Compensated Poisson Measure` · `CUSUM / Page–Hinkley Change-Point`

### V. Stochastic Optimal Control, Geometric Growth & Coherent Tail Risk
Hợp nhất bài toán điều khiển tồn kho tối ưu qua phương trình đạo hàm riêng HJB với phân bổ tăng trưởng hình học Merton–Kelly (giảm phương sai danh mục bậc hai), ràng buộc dưới thước đo rủi ro lồi nhất quán Rockafellar–Uryasev CVaR và lý thuyết giá trị cực biên.

$$r(s,q,t) = s - q\,\gamma\,\sigma^2(T-t), \qquad \text{CVaR}_\alpha(L) = \min_{\zeta}\left\{\zeta + \frac{1}{1-\alpha}\mathbb{E}[(L-\zeta)^+]\right\}$$

**Reference Anchors:** `HJB / Avellaneda–Stoikov Indifference Control` · `Merton CRRA & Fractional Kelly Scaling` · `Rockafellar–Uryasev CVaR & EVT (GPD)`

### VI. Combinatorial Overfitting Control & Sequential Live Auditing
Kiểm chứng tính bền vững ngoài mẫu bằng phân hoạch tổ hợp thanh lọc rò rỉ thời gian (CPCV / PBO), hiệu chỉnh tỷ số hiệu năng trước sai lệch thử nghiệm bội và mô-men bậc cao (Deflated Sharpe Ratio), cùng kiểm định tỷ số xác suất tuần tự theo thời gian thực.

$$\text{PBO} = P\!\left(\ln\frac{\bar{\omega}_c}{1-\bar{\omega}_c} \le 0\right), \qquad \Lambda_n = \sum_{i=1}^n \ln\frac{f(R_i \mid H_1)}{f(R_i \mid H_0)}$$

**Reference Anchors:** `Combinatorial Purged Cross-Validation (CPCV)` · `Deflated Sharpe Ratio (Bailey–López de Prado)` · `Circular Block Bootstrap & Wald SPRT`
