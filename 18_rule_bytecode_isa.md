# 18. Ngữ Nghĩa Vận Hành (Small-Step Semantics) Cho Máy Ảo Bytecode `QBC1`

## 1. Hình thức hóa Máy Ảo Stack (`QBC1`)
Trình thực thi luật quyết định là một máy trạng thái hữu hạn xác định $\mathcal{M} = (\mathcal{C}, \mathcal{F}, R_t)$ hoạt động trên cấu hình $\langle \text{pc},\ \Sigma,\ \text{out} \rangle$, trong đó:
- $\text{pc} \in \{0, \dots, |\mathcal{C}|-1\}$ là bộ đếm chương trình (Program Counter).
- $\Sigma \in \mathbb{V}^*$ là ngăn xếp toán hạng (Value Stack, độ sâu tối đa tĩnh $\le 16$ phần tử).
- $\text{out} \in (\text{Intent} \times \text{Engine})$ là kết quả phát ra trước lệnh `HALT`.

## 2. Quy tắc chuyển trạng thái bước nhỏ (Small-Step Operational Semantics)
Một số quy tắc suy diễn hình thức tiêu biểu:

$$\frac{\mathcal{C}[\text{pc}] = \texttt{LOAD\_REG\_LOW32}}{\langle \text{pc},\ \Sigma \rangle \longrightarrow \langle \text{pc}+1,\ (R_t \mathbin{\&} \texttt{0xFFFFFFFF}) :: \Sigma \rangle}$$

$$\frac{\mathcal{C}[\text{pc}] = \texttt{LOAD\_FEATURE\_F32}\ k}{\langle \text{pc},\ \Sigma \rangle \longrightarrow \langle \text{pc}+2,\ \mathcal{F}[k] :: \Sigma \rangle}$$

$$\frac{\mathcal{C}[\text{pc}] = \texttt{CMP\_GT\_F32}}{\langle \text{pc},\ b :: a :: \Sigma \rangle \longrightarrow \langle \text{pc}+1,\ \mathbb{I}(a > b) :: \Sigma \rangle}$$

$$\frac{\mathcal{C}[\text{pc}] = \texttt{JZ}\ \delta \qquad c = 0}{\langle \text{pc},\ c :: \Sigma \rangle \longrightarrow \langle \text{pc} + 3 + \delta,\ \Sigma \rangle}, \qquad \frac{\mathcal{C}[\text{pc}] = \texttt{JZ}\ \delta \qquad c \neq 0}{\langle \text{pc},\ c :: \Sigma \rangle \longrightarrow \langle \text{pc} + 3,\ \Sigma \rangle}$$

## 3. Tính chất dừng tất định (Guaranteed Termination — DAG Control Flow)
Trình biên dịch `preset_codec.py` chỉ sinh bước nhảy tiến ($\delta > 0$) cho cấu trúc `JZ` trong đồ thị luồng điều khiển phi chu trình (DAG). Do đó với mọi đầu vào thị trường $\mathcal{F}$ và mọi thanh ghi $R_t$, máy ảo **đảm bảo dừng sau tối đa $|\mathcal{C}|$ bước** (không bao giờ treo vòng lặp vô tận trong `OnNewBar()` của MT5).

## 4. Toàn vẹn mã máy bằng CRC16-CCITT (`0x1021`)
Header 8 byte đầu của file `.qbc` gồm `"QBC1"` + `code_len: u16` + `crc16: u16`, với đa thức sinh chuẩn viễn thông CCITT trên $\mathbb{F}_2[x]$:

$$G_{\text{CCITT}}(x) = x^{16} + x^{12} + x^{5} + 1 \quad (\text{init } \texttt{0xFFFF})$$

## 5. Bảng Opcode & Feature ID
- **Opcodes:** `0x01 LOAD_REG_LOW32`, `0x02 LOAD_FEATURE_F32 <id>`, `0x03 PUSH_F32 <f32>`, `0x04 PUSH_U32 <u32>`, `0x10 AND_U32`, `0x11 EQ_U32`, `0x12 CMP_GT_F32`, `0x13 CMP_LT_F32`, `0x14 AND_BOOL`, `0x15 OR_BOOL`, `0x20 JZ <i16>`, `0x21 JMP <i16>`, `0x30 EMIT_INTENT <intent:u8> <engine:u8>`, `0xFF HALT`.
- **Feature Map:** `0x00=HURST`, `0x01=VAR_RATIO`, `0x02=KALMAN_VEL_NORM`, `0x03=Z_SCORE`, `0x04=OU_HALFLIFE`, `0x05=EWMA_VOL`, `0x06=EQUITY_DD_PCT`.
