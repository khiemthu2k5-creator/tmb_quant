# 04. Quantitative Risk Management, Kelly Criterion & Portfolio Math

Một mô hình có lợi thế thống kê (**Positive Edge**) vẫn sẽ cháy tài khoản nếu kích thước lệnh (**Position Sizing**) vượt quá ngưỡng chịu đựng của chuỗi thua lỗ liên tiếp (**Variance & Drawdown**).

---

## 1. Dynamic Position Sizing Model

### 1.1. Công thức cơ bản (Fixed Fractional + Slippage Buffer)
Khối lượng vào lệnh $Q$ (tính bằng units/lots/contracts) được tính chính xác trước khi đặt lệnh Limit:
$$Q = \frac{E_{\text{current}} \times r_{\text{adj}}}{\left|P_{\text{entry}} - P_{\text{sl}}\right| + \text{Spread}_{\text{avg}} + 2 \times \text{Slippage}_{\text{est}}}$$
Trong đó:
- $E_{\text{current}}$: Vốn chủ sở hữu (Account Equity) hiện tại.
- $r_{\text{adj}}$: Tỷ lệ rủi ro điều chỉnh theo chất lượng setup (Tiered Risk Allocation):
  - **Tier A+ (Có SMT Divergence + đúng Macro Window + đúng HTF Bias):** $r = 1.00\%$.
  - **Tier A (Đủ 4 bước tiêu chuẩn, không có SMT):** $r = 0.50\%$.
  - **Tier B (Phiên NY PM hoặc Regime kém lý tưởng):** $r = 0.25\%$.

---

## 2. Fractional Kelly Criterion (Tối ưu hóa tăng trưởng kép)

Công thức Kelly đầy đủ cho xác suất thắng $p$, xác suất thua $q = 1 - p$, và tỷ lệ lợi nhuận/rủi ro trung bình $b = \text{AvgWin}_R / \text{AvgLoss}_R$:
$$f^* = \frac{p \cdot b - q}{b}$$
- **Ví dụ thực tế với LGEM:** Giả sử backtest cho $p = 0.42$ (Winrate 42%), $q = 0.58$, $b = 2.8$ (R:R trung bình sau scaling là 2.8R):
  $$f^* = \frac{0.42 \times 2.8 - 0.58}{2.8} = \frac{1.176 - 0.58}{2.8} \approx 21.28\%$$
- **Tại sao KHÔNG BAO GIỜ đánh Full Kelly ($21.28\%$)?** Full Kelly tạo ra Drawdown kinh hoàng (có thể sụt 50-70% tài khoản khi gặp chuỗi thua). Các quỹ định lượng chỉ sử dụng **Fraction-Kelly** rất nhỏ ($\lambda \in [0.03, 0.05]$ tương đương $0.5\% - 1.0\%$ mỗi lệnh) để giữ đường cong vốn (**Equity Curve**) mượt mà và tối đa hóa tỷ số Sharpe.

---

## 3. Expectancy, Profit Factor & Risk of Ruin (RoR)

### 3.1. Mathematical Expectancy ($E$) & Profit Factor ($PF$)
$$E = (p \times \text{AvgWin}_R) - (q \times 1.0R), \qquad PF = \frac{p \times \text{AvgWin}_R}{q \times 1.0R}$$
Một hệ thống đạt chuẩn triển khai vốn thật (**Production Grade**) cần duy trì $E \ge +0.35R$ và $PF \ge 1.80$ trên mẫu tối thiểu $N \ge 200$ lệnh Out-of-Sample.

### 3.2. Ma trận Kỳ vọng (Expectancy Matrix theo Winrate & R:R)

| Win Rate ($p$) | $R:R = 1:2.0$ | $R:R = 1:2.5$ (Min) | $R:R = 1:3.0$ | $R:R = 1:4.0$ |
| :---: | :---: | :---: | :---: | :---: |
| **30%** | `-0.10 R` ($PF=0.86$) | `+0.05 R` ($PF=1.07$) | `+0.20 R` ($PF=1.29$) | `+0.50 R` ($PF=1.71$) |
| **35%** | `+0.05 R` ($PF=1.08$) | `+0.225 R` ($PF=1.35$) | `+0.40 R` ($PF=1.62$) | `+0.75 R` ($PF=2.15$) |
| **40%** | `+0.20 R` ($PF=1.33$) | `+0.40 R` ($PF=1.67$) | `+0.60 R` ($PF=2.00$) | `+1.00 R` ($PF=2.67$) |
| **45%** | `+0.35 R` ($PF=1.64$) | `+0.575 R` ($PF=2.05$) | `+0.80 R` ($PF=2.45$) | `+1.25 R` ($PF=3.27$) |
| **50%** | `+0.50 R` ($PF=2.00$) | `+0.75 R` ($PF=2.50$) | `+1.00 R` ($PF=3.00$) | `+1.50 R` ($PF=4.00$) |

### 3.3. Risk of Ruin (Xác suất cháy tài khoản / chạm Max DD $D$)
Với rủi ro $r$ mỗi lệnh và ngưỡng cắt tài khoản (Max Drawdown Limit) $D$ (ví dụ $D = 10\%$ theo luật Prop Firm hoặc quỹ nội bộ), số đơn vị rủi ro tối đa là $K = D / r$:
$$\text{RoR} \approx \left(\frac{1 - \text{Edge}}{1 + \text{Edge}}\right)^K \quad \text{hoặc mô phỏng Monte Carlo } 10{,}000 \text{ lần hoán vị chuỗi lệnh}$$
Với $r = 0.5\%$ ($K = 20$ lần thua ròng liên tiếp mới chạm $10\%$ DD) và $E = +0.40R$, xác suất chạm mức lỗ $10\%$ trong 100 lệnh là **$< 0.8\%$**.

---

## 4. Multi-Level Circuit Breakers & Correlation Exposure Cap

1. **Session / Daily Circuit Breaker (`-2.0%` hoặc `2 lệnh thua liên tiếp`):**
   - Khóa toàn bộ quyền đặt lệnh cho đến `00:00 EST` ngày hôm sau. Chống tuyệt đối tâm lý gỡ gạc (*Revenge Trading*).
2. **Weekly Drawdown Circuit Breaker (`-4.5%`):**
   - Hạ kích thước rủi ro mỗi lệnh xuống còn `0.25%` cho đến khi tài khoản hồi phục được `50%` phần sụt giảm.
3. **Portfolio Correlation Cap ($\rho_{\max} = 0.75$):**
   - Không mở cùng lúc 2 vị thế cùng chiều trên các cặp có hệ số tương quan 30 ngày $\rho > 0.75$ (ví dụ: không Buy `EURUSD` và Buy `GBPUSD` cùng lúc với full risk mỗi cặp; nếu vào cả 2 thì tổng rủi ro cộng gộp không vượt quá `1.0%`).
