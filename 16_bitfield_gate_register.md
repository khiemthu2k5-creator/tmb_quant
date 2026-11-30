# 16. Đại Số Boolean Trên Thanh Ghi 64-Bit (`ulong GateRegister`)

## 1. Biểu diễn trạng thái dưới dạng không gian vector nhị phân $\mathbb{F}_2^{64}$
Toàn bộ trạng thái logic rời rạc của hệ thống tại thời điểm $t$ được ánh xạ đẳng cấu vào một từ máy 64-bit $R_t \in \{0, 1\}^{64}$ (`ulong` trong MQL5). Việc đánh giá bất kỳ tổ hợp điều kiện vào lệnh nào quy về một **hàm vị từ Boolean thuần túy (Bitwise Predicate)**:

$$\Phi_{\mathcal{M}, \mathcal{F}}(R_t) = \mathbb{I}\Big[(R_t \mathbin{\&} \mathcal{M}_{\text{req}}) = \mathcal{M}_{\text{req}}\Big] \wedge \mathbb{I}\Big[(R_t \mathbin{\&} \mathcal{M}_{\text{forbid}}) = 0\Big]$$

Ưu điểm tuyệt đối so với nhánh điều kiện `if/else` truyền thống:
- **Deterministic Snapshot:** Toàn bộ trạng thái điều kiện được lưu chụp chỉ bằng đúng `8 byte` (`uint64`) trong nhật ký giao dịch.
- **Branchless Evaluation:** Giảm thiểu rẽ nhánh ở vòng lặp nóng trên MQL5; chỉ cần 2 phép toán bit (`AND` và `CMP`).

## 2. Sơ đồ phân vùng Bit-Packing 64-bit (`MSB 63 ... LSB 0`)
```text
[63 ........ 36] [35..32] [31 ...... 24] [23 .. 20] [19..17] [16..12] [11..8] [7 .. 0]
   RESERVED       EXEC     QUANT_SCORE    DCA_CNT    ARBITER  SIGNALS  REGIME  OPS_GATE
    (28 bits)     (4b)       (8 bits)     (4 bits)   (3 bits) (5 bits) (4 bits) (8 bits)
```

## 3. Bảng đặc tả đầy đủ 64 bit

| Bit | Mặt nạ Hex (`ulong`) | Ký hiệu cờ | Điều kiện toán học kích hoạt (`bit = 1`) |
|---|---|---|---|
| `0` | `0x0000000000000001` | `GATE_DATA_READY` | Buffer đủ $N$ bar và không có `NaN/Inf` |
| `1` | `0x0000000000000002` | `GATE_SESSION_ACTIVE` | Giờ hiện tại $\in [h_{\text{start}}, h_{\text{end}}]$ và ngoài Rollover |
| `2` | `0x0000000000000004` | `GATE_SPREAD_OK` | $\text{Spread} \le \text{max\_spread}$ và $s_{\text{eff}}$ bình thường |
| `3` | `0x0000000000000008` | `GATE_VOL_NORMAL` | BNS Jump $\hat{J}_t \le 0.35$, CUSUM $S_t^+ \le 5.0$, $\rho_{\text{vol}} \le 2.5$ |
| `4` | `0x0000000000000010` | `GATE_MARGIN_OK` | $\text{MarginLevel}_{\text{proj}} \ge 500\%$ |
| `5` | `0x0000000000000020` | `GATE_DD_OK` | $\text{Drawdown}_t < \text{hard\_equity\_cut\_pct}$ |
| `6` | `0x0000000000000040` | `GATE_COOLDOWN_OK` | Số bar từ lần thoát cuối $\ge \text{cooldown}_{\text{eff}}$ |
| `7` | `0x0000000000000080` | `GATE_NEWS_CLEAR` | Ngoài cửa sổ tin đỏ MT5 Calendar $\pm 30$ phút |
| `8` | `0x0000000000000100` | `REGIME_TREND_PERSISTENT` | $\hat{H} > 0.55,\ VR(q) > 1.05,\ P(\text{Trend}) > 0.70,\ H_{\text{ent}} < 0.61$ |
| `9` | `0x0000000000000200` | `REGIME_MEAN_REVERT` | $\hat{H} < 0.45,\ VR(q) < 0.95,\ P(\text{MR}) > 0.70,\ H_{\text{ent}} < 0.61$ |
| `10` | `0x0000000000000400` | `REGIME_HTF_BULL` | HTF EMA50 > EMA200 và $\tilde{v}_t > 0.50$ |
| `11` | `0x0000000000000800` | `REGIME_HTF_BEAR` | HTF EMA50 < EMA200 và $\tilde{v}_t < -0.50$ |
| `12` | `0x0000000000001000` | `SIG_SINGLE_LONG_PULLBACK` | Tín hiệu Pullback + Breakout nến Engine A (Long) |
| `13` | `0x0000000000002000` | `SIG_SINGLE_SHORT_PULLBACK` | Tín hiệu Pullback + Breakdown nến Engine A (Short) |
| `14` | `0x0000000000004000` | `OU_HALFLIFE_VALID` | $t_{\text{DF}} < -2.58$ và $t_{1/2} \in [4.0, 48.0]$ |
| `15` | `0x0000000000008000` | `SIG_DCA_ZSCORE_LONG` | $Z_t \le -Z_{\text{req}}(k)$ và $k < K_{\text{eff}}$ |
| `16` | `0x0000000000010000` | `SIG_DCA_ZSCORE_SHORT` | $Z_t \ge +Z_{\text{req}}(k)$ và $k < K_{\text{eff}}$ |
| `17` | `0x0000000000020000` | `ARB_ENGINE_A_ACTIVE` | Máy trạng thái đang giữ vị thế Engine A |
| `18` | `0x0000000000040000` | `ARB_ENGINE_B_ACTIVE` | Máy trạng thái đang giữ rổ Engine B |
| `19` | `0x0000000000080000` | `ARB_RECOVERY_FREEZE` | Đóng băng mở thêm tầng DCA |
| `20..23` | `0x0000000000F00000` | `DCA_LAYER_COUNT` | Số nguyên 4-bit $k \in [0..15]$ |
| `24..31` | `0x00000000FF000000` | `QUANT_CONFIDENCE` | Điểm tổng hợp lượng tử hóa 8-bit $[0..255]$ |
| `32..35` | `0x0000000F00000000` | `EXEC_FLAGS` | Bit 32: `BE_ARMED`, 33: `TRAIL`, 34: `SKEW`, 35: `KILL` |

## 4. Điểm tin cậy Hamming Weight & Quantization (`bits 24..31`)
Giá trị `QUANT_CONFIDENCE` $\in \{0, \dots, 255\}$ mã hóa độ tin cậy chế độ thông qua entropy chuẩn hóa và khoảng cách $\chi^2$:

$$C_t = \left\lfloor 255 \cdot \left(1 - \frac{H_{\text{ent}}(S_t)}{\ln 2}\right) \cdot \exp\left(-0.5 D_{\text{KL}}\right) \right\rfloor$$

Ghi trực tiếp vào thanh ghi bằng phép dịch bit:
```cpp
gateReg = (gateReg & ~(ulong)0x00000000FF000000) | (((ulong)(conf & 0xFF)) << 24);
```
