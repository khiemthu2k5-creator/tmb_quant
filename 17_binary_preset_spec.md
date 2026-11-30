# 17. Đặc Tả Nhị Phân IEEE-754 & Đại Số GF(2) CRC32 Cho Gói `.bin` (`QM5H`)

## 1. Biểu diễn dấu phẩy động IEEE-754 `binary32`
Toàn bộ 19 tham số thực trong khung cấu hình `128 byte` (Little-Endian) được mã hóa theo chuẩn **IEEE-754 Single Precision (`float32`, 32 bit)**. Giá trị thực $v$ được giải mã từ bit dấu $s \in \{0,1\}$, 8 bit mũ dịch chuyển $E \in [1, 254]$ và 23 bit định trị $f_1 \dots f_{23}$:

$$v = (-1)^s \times \left(1 + \sum_{i=1}^{23} b_{23-i}\,2^{-i}\right) \times 2^{E - 127}$$

Trên kiến trúc x86/x64 (Windows/MT5), 4 byte lưu theo thứ tự **Little-Endian** (byte có trọng số thấp nhất LSB nằm ở địa chỉ thấp nhất).

## 2. Trường đa thức GF(2) cho Kiểm chứng Toàn vẹn CRC-32 IEEE 802.3
Để phát hiện sai hỏng bit khi truyền tải hoặc lưu trữ file cấu hình trên VPS, 124 byte đầu (`0x00..0x7B`) được coi là một đa thức $M(x)$ bậc $< 992$ trên trường hữu hạn **Galois Field $\mathbb{F}_2[x]$**. Phần dư kiểm tra 32-bit tại offset `0x7C..0x7F` được tính qua phép chia đa thức modulo đa thức sinh bất khả quy chuẩn IEEE 802.3:

$$G(x) = x^{32} + x^{26} + x^{23} + x^{22} + x^{16} + x^{12} + x^{11} + x^{10} + x^{8} + x^{7} + x^{5} + x^{4} + x^{2} + x + 1$$

$$R(x) = \Big(M(x) \cdot x^{32}\Big) \bmod G(x) \quad \text{trên } \mathbb{F}_2[x]$$

Bất kỳ sự đảo bit đơn lẻ, đảo 2 bit hoặc cụm lỗi dài $\le 32$ bit nào đều tạo ra $R'(x) \neq R(x)$ với xác suất phát hiện $100\%$.

## 3. Bố cục cấu trúc nhị phân (`128 bytes` = `1024 bits`)
Chuỗi struct đóng gói: `<4sHH8sI19f4BQ16s` + `<I` (`CRC32`).

| Offset | Bytes | Kiểu | Trường | Ý nghĩa vật lý / định lượng |
|---|---|---|---|---|
| `0x00` | 4 | `char[4]` | `magic` | `"QM5H"` (`51 4D 35 48`) |
| `0x04` | 2 | `uint16` | `version` | `0x0100` (v1.0) |
| `0x06` | 2 | `uint16` | `flags` | Bitmask kích hoạt 5 phân hệ (`0x001F`) |
| `0x08` | 8 | `char[8]` | `symbol` | `"XAUUSD\0\0"` |
| `0x10` | 4 | `uint32` | `magic_number` | `20261128` (`0x01352908`) |
| `0x14` | 4 | `float32` | `hurst_trend_th` | Ngưỡng $H_{\text{trend}} = 0.55$ |
| `0x18` | 4 | `float32` | `hurst_mr_th` | Ngưỡng $H_{\text{mr}} = 0.45$ |
| `0x1C` | 4 | `float32` | `kalman_q_pos` | Nhiễu quá trình vị trí $q_{\text{pos}} = 0.01$ |
| `0x20` | 4 | `float32` | `kalman_q_vel` | Nhiễu quá trình vận tốc $q_{\text{vel}} = 0.001$ |
| `0x24` | 4 | `float32` | `kalman_r_obs` | Nhiễu quan sát $R = 0.50$ |
| `0x28` | 4 | `float32` | `ewma_lambda` | Hệ số suy giảm EWMA $\lambda = 0.94$ |
| `0x2C` | 4 | `float32` | `target_ann_vol` | Biến động mục tiêu năm $\sigma_{\text{target}} = 0.15$ |
| `0x30` | 4 | `float32` | `kelly_fraction` | Quarter-Kelly $c_{\text{kelly}} = 0.25$ |
| `0x34` | 4 | `float32` | `single_rr_ratio` | Tỷ lệ TP/SL Engine A $= 3.0$ |
| `0x38` | 4 | `float32` | `single_be_trigger_r` | Mốc kích hoạt BE $= 1.2R$ |
| `0x3C` | 4 | `float32` | `single_be_lock_r` | Mốc khóa lãi BE $= 0.1R$ |
| `0x40` | 4 | `float32` | `ou_halflife_min_bars` | $t_{1/2,\min} = 4.0$ nến |
| `0x44` | 4 | `float32` | `ou_halflife_max_bars` | $t_{1/2,\max} = 48.0$ nến |
| `0x48` | 4 | `float32` | `dca_z_entry` | Ngưỡng Z-score khởi tạo $Z_0 = 1.75$ |
| `0x4C` | 4 | `float32` | `dca_z_step` | Bước tăng Z-score $Z_{\text{step}} = 0.75$ |
| `0x50` | 4 | `float32` | `dca_lot_mult` | Hệ số nhân lot giới hạn $m = 1.35$ |
| `0x54` | 4 | `float32` | `dca_skew_gamma` | Hệ số HJB Inventory Skew $\gamma = 0.18$ |
| `0x58` | 4 | `float32` | `hard_equity_cut_pct` | Trần cắt lỗ rổ $= 12.0\%$ |
| `0x5C` | 4 | `float32` | `max_spread_points` | Trần spread $= 35.0$ points |
| `0x60..0x63` | 4 | `4×uint8` | `layers, cd, h_s, h_e` | `5`, `5`, `13`, `23` (`05 05 0D 17`) |
| `0x64` | 8 | `uint64` | `gate_required_mask` | `0x00000000000000FF` |
| `0x6C` | 16 | `bytes[16]` | `reserved` | `0x00` × 16 |
| `0x7C` | 4 | `uint32` | `crc32` | `0x403D1F4F` (đã xác thực) |
