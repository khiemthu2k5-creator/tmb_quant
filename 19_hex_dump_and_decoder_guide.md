# 19. Bảng Bit Tuyệt Đối (1024-Bit Stream), Giải Mã IEEE-754 & Vết Stack Máy Ảo

Toàn bộ dữ liệu nhị phân, chuỗi bit và vết thực thi VM bên dưới được trích xuất trực tiếp từ công cụ [preset_codec.py](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/tools/preset_codec.py) trên hai tệp thực tế [xauusd_hybrid_v1.bin](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/xauusd_hybrid_v1.bin) và [rule_program_v1.qbc](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/rule_program_v1.qbc).

## 1. Biểu diễn 1024-Bit thô (`0`/`1`) của `xauusd_hybrid_v1.bin`
Tệp lưu đầy đủ dạng text tại [xauusd_hybrid_v1_bits.txt](file:///d:/DU_AN_THONG_MINH/quant_mt5_hybrid_docs/bin/xauusd_hybrid_v1_bits.txt) (32 từ 32-bit, tổng `1024 bits`, CRC32 `0x403D1F4F`):

```text
0x0000: 01010001 01001101 00110101 01001000  [51 4D 35 48]  ("QM5H")
0x0004: 00000000 00000001 00011111 00000000  [00 01 1F 00]  (ver=0x0100, flags=0x001F)
0x0008: 01011000 01000001 01010101 01010101  [58 41 55 55]  ("XAUU")
0x000C: 01010011 01000100 00000000 00000000  [53 44 00 00]  ("SD\0\0")
0x0010: 00001000 00101001 00110101 00000001  [08 29 35 01]  (magic=20261128)
0x0014: 11001101 11001100 00001100 00111111  [CD CC 0C 3F]  (hurst_trend=0.55)
0x0018: 01100110 01100110 11100110 00111110  [66 66 E6 3E]  (hurst_mr=0.45)
0x001C: 00001010 11010111 00100011 00111100  [0A D7 23 3C]  (kalman_q_pos=0.01)
0x0020: 01101111 00010010 10000011 00111010  [6F 12 83 3A]  (kalman_q_vel=0.001)
0x0024: 00000000 00000000 00000000 00111111  [00 00 00 3F]  (kalman_r_obs=0.50)
0x0028: 11010111 10100011 01110000 00111111  [D7 A3 70 3F]  (ewma_lambda=0.94)
0x002C: 10011010 10011001 00011001 00111110  [9A 99 19 3E]  (target_ann_vol=0.15)
0x0030: 00000000 00000000 10000000 00111110  [00 00 80 3E]  (kelly_fraction=0.25)
0x0034: 00000000 00000000 01000000 01000000  [00 00 40 40]  (single_rr=3.0)
0x0038: 10011010 10011001 10011001 00111111  [9A 99 99 3F]  (be_trigger=1.2)
0x003C: 11001101 11001100 11001100 00111101  [CD CC CC 3D]  (be_lock=0.1)
0x0040: 00000000 00000000 10000000 01000000  [00 00 80 40]  (ou_hl_min=4.0)
0x0044: 00000000 00000000 01000000 01000010  [00 00 40 42]  (ou_hl_max=48.0)
0x0048: 00000000 00000000 11100000 00111111  [00 00 E0 3F]  (dca_z_entry=1.75)
0x004C: 00000000 00000000 01000000 00111111  [00 00 40 3F]  (dca_z_step=0.75)
0x0050: 11001101 11001100 10101100 00111111  [CD CC AC 3F]  (dca_lot_mult=1.35)
0x0054: 11101100 01010001 00111000 00111110  [EC 51 38 3E]  (dca_skew_gamma=0.18)
0x0058: 00000000 00000000 01000000 01000001  [00 00 40 41]  (hard_eq_cut=12.0)
0x005C: 00000000 00000000 00001100 01000010  [00 00 0C 42]  (max_spread=35.0)
0x0060: 00000101 00000101 00001101 00010111  [05 05 0D 17]  (layers=5, cd=5, 13..23h)
0x0064: 11111111 00000000 00000000 00000000  [FF 00 00 00]  (gate_mask low32)
0x0068: 00000000 00000000 00000000 00000000  [00 00 00 00]  (gate_mask high32)
0x006C: 00000000 00000000 00000000 00000000  [00 00 00 00]  (reserved[0..3])
0x0070: 00000000 00000000 00000000 00000000  [00 00 00 00]  (reserved[4..7])
0x0074: 00000000 00000000 00000000 00000000  [00 00 00 00]  (reserved[8..11])
0x0078: 00000000 00000000 00000000 00000000  [00 00 00 00]  (reserved[12..15])
0x007C: 01001111 00011111 00111101 01000000  [4F 1F 3D 40]  (CRC32=0x403D1F4F)
```

## 2. Phân rã IEEE-754 (`Sign | Exponent 8b | Mantissa 23b`)
| Tham số | Little-Endian Hex | `uint32` Big-Endian | Phân rã bit IEEE-754 |
|---|---|---|---|
| `hurst_trend_th (0.55)` | `CD CC 0C 3F` | `0x3F0CCCCD` | `0 \| 01111110 \| 00011001100110011001101` |
| `hurst_mr_th (0.45)` | `66 66 E6 3E` | `0x3EE66666` | `0 \| 01111101 \| 11001100110011001100110` |
| `ewma_lambda (0.94)` | `D7 A3 70 3F` | `0x3F70A3D7` | `0 \| 01111110 \| 11100001010001111010111` |
| `dca_z_entry (1.75)` | `00 00 E0 3F` | `0x3FE00000` | `0 \| 01111111 \| 11000000000000000000000` |
| `dca_skew_gamma (0.18)` | `EC 51 38 3E` | `0x3E3851EC` | `0 \| 01111100 \| 01110000101000111101100` |
| `hard_equity_cut_pct (12.0)` | `00 00 40 41` | `0x41400000` | `0 \| 10000010 \| 10000000000000000000000` |

## 3. Hex Dump & Vết thực thi Stack VM `rule_program_v1.qbc` (87 bytes)
```text
0000: 51 42 43 31 4F 00 D9 61 01 04 FF 00 00 00 10 04  |QBC1O..a........|
0010: FF 00 00 00 11 20 3B 00 02 06 03 00 00 40 41 13  |..... ;......@A.|
0020: 20 30 00 02 00 03 CD CC 0C 3F 12 02 02 03 00 00  | 0.......?......|
0030: 00 3F 12 14 20 04 00 30 01 01 FF 02 00 03 66 66  |.?.. ..0......ff|
0040: E6 3E 13 02 03 03 00 00 E0 BF 13 14 20 04 00 30  |.>.......... ..0|
0050: 01 02 FF 30 00 00 FF                             |...0...|
```
*(Magic `"QBC1"`, `code_len=79B`, `CRC16-CCITT = 0x61D9`.)*

### Vết thực thi từng bước (Execution Trace) — Kịch bản 2 (`Mean-Reverting Extreme Z-Score`)
Đầu vào: `reg64 = 0x00000000000042FF`, $H = 0.37$, $Z_t = -2.15$, $\text{DD} = 3.2\%$:
```text
pc=0000 LOAD_REG_LOW32 -> push 0x000042FF
pc=0001 PUSH_U32 0x000000FF
pc=0006 AND_U32 -> 0x000000FF
pc=0007 PUSH_U32 0x000000FF
pc=000C EQ_U32 -> 1
pc=000D JZ cond=1 -> pc=0010
pc=0010 LOAD_FEATURE_F32 EQUITY_DD_PCT -> push 3.2000
pc=0012 PUSH_F32 12.0000
pc=0017 CMP_LT_F32 (3.2000 < 12.0000) -> 1
pc=0018 JZ cond=1 -> pc=001B
pc=001B LOAD_FEATURE_F32 HURST -> push 0.3700
pc=001D PUSH_F32 0.5500
pc=0022 CMP_GT_F32 (0.3700 > 0.5500) -> 0
pc=0023 LOAD_FEATURE_F32 KALMAN_VEL_NORM -> push -0.1500
pc=0025 PUSH_F32 0.5000
pc=002A CMP_GT_F32 (-0.1500 > 0.5000) -> 0
pc=002B AND_BOOL -> 0
pc=002C JZ cond=0 -> pc=0033          ; Rẽ nhánh sang kiểm tra Engine B
pc=0033 LOAD_FEATURE_F32 HURST -> push 0.3700
pc=0035 PUSH_F32 0.4500
pc=003A CMP_LT_F32 (0.3700 < 0.4500) -> 1
pc=003B LOAD_FEATURE_F32 Z_SCORE -> push -2.1500
pc=003D PUSH_F32 -1.7500
pc=0042 CMP_LT_F32 (-2.1500 < -1.7500) -> 1
pc=0043 AND_BOOL -> 1
pc=0044 JZ cond=1 -> pc=0047
pc=0047 EMIT_INTENT LONG via DCA_B
pc=004A HALT
```

- **Case 1** (`reg64 = 0x00000000000005FF`, $H=0.62, \tilde{v}_t=0.85, \text{DD}=1.8\%$): VM rẽ qua `pc=002F` → `EMIT_INTENT LONG via SINGLE_A`.
- **Case 3** (`reg64 = 0x00000000000042FF`, $\text{DD}=12.5\%$): VM ngắt ngay tại `pc=0018 JZ -> pc=004B` → `EMIT_INTENT FLAT via NONE`.
