# 11. Dẫn Xuất HJB Avellaneda–Stoikov Cho Inventory-Skew TP & Định Cỡ Lot

## 1. Dẫn xuất bài toán điều khiển tồn kho tối ưu (HJB Optimal Inventory Control)
Xét tác tử quản lý rổ lệnh DCA đang nắm giữ lượng tồn kho có dấu $q \in \mathbb{Z}$ (số tầng hiệu dụng đã tích lũy, $q > 0$ cho rổ Long). Giá tham chiếu tuân theo $dS_t = \sigma\,dW_t$. Mục tiêu tại thời điểm đáo hạn $T$ là tối đa hóa kỳ vọng hữu dụng hàm mũ CARA với hệ số ghét rủi ro $\gamma > 0$:

$$u(s, x, q, t) = \sup_{\delta^a, \delta^b} \mathbb{E}_t\Big[-\exp\big(-\gamma (x + q S_T)\big)\Big]$$

Áp dụng nguyên lý quy hoạch động Bellman, hàm giá trị $u$ thỏa mãn phương trình đạo hàm riêng **Hamilton–Jacobi–Bellman (HJB)**:

$$\partial_t u + \frac{1}{2}\sigma^2 \partial_{ss} u + \max_{\delta^a}\lambda^a(\delta^a)\big[u(s, x + s + \delta^a, q - 1, t) - u\big] + \max_{\delta^b}\lambda^b(\delta^b)\big[u(s, x - s + \delta^b, q + 1, t) - u\big] = 0$$

Dùng phép biến đổi tách biến (ansatz) $u(s, x, q, t) = -\exp(-\gamma x)\exp(-\gamma \theta(s, q, t))$ và khai triển tiệm cận bậc hai quanh $\gamma \sigma^2$, ta thu được **giá giữ chỗ (Reservation / Indifference Price)** của tồn kho $q$:

$$r(s, q, t) = s - q\,\gamma\,\sigma^2 (T - t)$$

**Ý nghĩa kinh tế định lượng:** Khi tồn kho $q$ càng lớn (càng nhiều tầng DCA bị kẹt) và phương sai $\sigma^2$ càng cao, mức giá khiến nhà đầu tư "bằng lòng" thanh lý vị thế bị **kéo tụt xuống sát giá hòa vốn** tỷ lệ với $q\gamma\sigma^2$.

## 2. Ánh xạ công thức Inventory-Skewed Basket TP vào Engine B
Thay vì lấy công thức tuyến tính dễ bị âm lợi nhuận ròng dưới phí commission, `QM5H` sử dụng hàm suy giảm mũ trơn theo số tầng đang mở $n \in \{1, \dots, K\}$ với tham số ghét rủi ro `dca_skew_gamma = 0.18` (offset `0x54` trong `.bin`):

$$\Delta_{\text{TP}}(n) = \Delta_{\text{TP}, 0} \cdot \exp\big(-\gamma (n - 1)\big)$$

Trong đó $\Delta_{\text{TP}, 0} = \alpha_{\text{tp}} \cdot \hat{\sigma}_{\text{dev}, t}$. Giá hòa vốn rổ có bù ma sát phí sàn:

$$\bar{P}_n = \frac{\sum_{i=0}^{n-1} P_i q_i + \text{CommissionSwapAdj}}{\sum_{i=0}^{n-1} q_i}$$

Mức giá Take Profit chung cho toàn bộ rổ (Long):

$$P_{\text{TP, basket}}(n) = \bar{P}_n + \Delta_{\text{TP}}(n)$$

| Tầng đang mở ($n$) | Hệ số Inventory Skew $e^{-0.18(n-1)}$ | Hành vi thanh lý tối ưu |
|---|---|---|
| $n = 1$ | $1.000$ | Chờ hồi quy đầy đủ về trung bình |
| $n = 2$ | $0.835$ | Thu hẹp $16.5\%$ khoảng cách chốt rổ |
| $n = 3$ | $0.698$ | Kích hoạt `EXEC_BASKET_SKEW_ON` (bit 34) |
| $n = 4$ | $0.583$ | Ưu tiên giảm thời gian phơi nhiễm đuôi |
| $n = 5$ | $0.487$ | Đóng thoát nhanh ngay nhịp hồi kỹ thuật ngắn |

## 3. Bounded Geometric Lot Scaling (`dca_lot_mult = 1.35`)
Khối lượng tầng $k$ tuân theo chuỗi hình học bị chặn:

$$q_k = \text{NormalizeLot}(q_{\text{base}} \cdot m^k), \quad m = 1.35 \implies Q_{\max} = q_{\text{base}} \sum_{k=0}^{4} 1.35^k \approx 9.956\,q_{\text{base}}$$

Nhờ tốc độ tăng chậm ($m = 1.35$ thay vì $2.0$), $\bar{P}_n$ vẫn dịch sát về giá hiện tại đủ để thoát rổ theo $\Delta_{\text{TP}}(n)$, trong khi tổng đòn bẩy tích lũy vẫn giải được chính xác dưới ràng buộc Hard Equity Cut.
