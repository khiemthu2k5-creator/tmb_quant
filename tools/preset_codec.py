#!/usr/bin/env python3
"""Binary preset encoder/decoder and Rule-VM bytecode assembler/simulator
for the MT5 Quant Hybrid (Single-Order + Controlled DCA) architecture.
"""

from __future__ import annotations

import argparse
import json
import struct
import zlib
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

MAGIC_PRESET = b"QM5H"
VERSION_PRESET = 0x0100
PRESET_STRUCT_FMT = "<4sHH8sI19f4BQ16s"
# Payload size before CRC32 = 124 bytes; total = 128 bytes.

MAGIC_QBC = b"QBC1"

GATE_BITS: Dict[int, str] = {
    0: "GATE_DATA_READY",
    1: "GATE_SESSION_ACTIVE",
    2: "GATE_SPREAD_OK",
    3: "GATE_VOL_NORMAL",
    4: "GATE_MARGIN_OK",
    5: "GATE_DD_OK",
    6: "GATE_COOLDOWN_OK",
    7: "GATE_NEWS_CLEAR",
    8: "REGIME_TREND_PERSISTENT",
    9: "REGIME_MEAN_REVERT",
    10: "REGIME_HTF_BULL",
    11: "REGIME_HTF_BEAR",
    12: "SIG_SINGLE_LONG_PULLBACK",
    13: "SIG_SINGLE_SHORT_PULLBACK",
    14: "OU_HALFLIFE_VALID",
    15: "SIG_DCA_ZSCORE_LONG",
    16: "SIG_DCA_ZSCORE_SHORT",
    17: "ARB_ENGINE_A_ACTIVE",
    18: "ARB_ENGINE_B_ACTIVE",
    19: "ARB_RECOVERY_FREEZE",
    32: "EXEC_BE_ARMED",
    33: "EXEC_TRAIL_ACTIVE",
    34: "EXEC_BASKET_SKEW_ON",
    35: "EXEC_KILL_SWITCH_TRIPPED",
}

FEATURES: Dict[str, int] = {
    "HURST": 0,
    "VAR_RATIO": 1,
    "KALMAN_VEL_NORM": 2,
    "Z_SCORE": 3,
    "OU_HALFLIFE": 4,
    "EWMA_VOL": 5,
    "EQUITY_DD_PCT": 6,
}

INTENTS = {0: "FLAT", 1: "LONG", 2: "SHORT"}
ENGINES = {0: "NONE", 1: "SINGLE_A", 2: "DCA_B"}


@dataclass
class HybridPreset:
    """
    QM5H v1.0 Hybrid Preset — 128-byte binary frame.

    Default values below are INTENTIONALLY left as 0.0 / placeholder in this
    public release. Configure your own parameters derived from your own
    walk-forward optimisation on your broker's tick data, then call
    encode_preset() to serialise to .bin and load into MT5.

    Refer to docs 02–14 for the mathematical derivation of each parameter.
    Use tools/decoder.html to inspect any existing .bin file interactively.
    """
    version: int = VERSION_PRESET
    flags: int = 0b00011111          # bits 0..4 enabled by default
    symbol: str = "XAUUSD"
    magic_number: int = 0            # set your own EA magic number

    # ── Regime Detection (doc 03, 05) ─────────────────────────────────────
    hurst_trend_th: float = 0.0      # H > threshold → Engine A active
    hurst_mr_th: float = 0.0         # H < threshold → Engine B active

    # ── Kalman Filter noise covariances (doc 05) ───────────────────────────
    kalman_q_pos: float = 0.0        # process noise — position
    kalman_q_vel: float = 0.0        # process noise — velocity
    kalman_r_obs: float = 0.0        # observation noise

    # ── Volatility & Sizing (doc 14) ──────────────────────────────────────
    ewma_lambda: float = 0.0         # EWMA decay factor (e.g. 0.94)
    target_ann_vol: float = 0.0      # annualised vol target
    kelly_fraction: float = 0.0      # fractional Kelly multiplier

    # ── Engine A — Trend (doc 06, 07) ─────────────────────────────────────
    single_rr_ratio: float = 0.0     # R:R target for single order
    single_be_trigger_r: float = 0.0 # R-multiple to arm breakeven
    single_be_lock_r: float = 0.0    # R-lock offset above entry

    # ── Engine B — DCA / Mean-Reversion (doc 09, 10, 11) ──────────────────
    ou_halflife_min_bars: float = 0.0  # OU half-life lower bound (bars)
    ou_halflife_max_bars: float = 0.0  # OU half-life upper bound (bars)
    dca_z_entry: float = 0.0          # Z-score magnitude for first DCA
    dca_z_step: float = 0.0           # Z-score step between DCA layers
    dca_lot_mult: float = 0.0         # lot multiplier per DCA layer
    dca_skew_gamma: float = 0.0       # HJB inventory-skew TP coefficient

    # ── Guard Rails (doc 12, 15) ──────────────────────────────────────────
    hard_equity_cut_pct: float = 0.0  # hard equity stop (% drawdown)
    max_spread_points: float = 0.0    # max spread filter (points)

    # ── Session & Control (doc 08, 16) ────────────────────────────────────
    max_dca_layers: int = 0           # maximum DCA basket depth
    cooldown_bars: int = 0            # post-trade cooldown (bars)
    session_start_hour: int = 0       # trading session open (UTC)
    session_end_hour: int = 0         # trading session close (UTC)
    gate_required_mask: int = 0x00000000000000FF  # gate bitmask (doc 16)


def encode_preset(preset: HybridPreset) -> bytes:
    """Serialize HybridPreset into a 128-byte binary frame with CRC32."""
    sym_bytes = preset.symbol.encode("ascii")[:8].ljust(8, b"\x00")
    payload = struct.pack(
        PRESET_STRUCT_FMT,
        MAGIC_PRESET,
        preset.version,
        preset.flags,
        sym_bytes,
        preset.magic_number,
        preset.hurst_trend_th,
        preset.hurst_mr_th,
        preset.kalman_q_pos,
        preset.kalman_q_vel,
        preset.kalman_r_obs,
        preset.ewma_lambda,
        preset.target_ann_vol,
        preset.kelly_fraction,
        preset.single_rr_ratio,
        preset.single_be_trigger_r,
        preset.single_be_lock_r,
        preset.ou_halflife_min_bars,
        preset.ou_halflife_max_bars,
        preset.dca_z_entry,
        preset.dca_z_step,
        preset.dca_lot_mult,
        preset.dca_skew_gamma,
        preset.hard_equity_cut_pct,
        preset.max_spread_points,
        preset.max_dca_layers,
        preset.cooldown_bars,
        preset.session_start_hour,
        preset.session_end_hour,
        preset.gate_required_mask,
        b"\x00" * 16,
    )
    assert len(payload) == 124, f"Expected 124B payload, got {len(payload)}"
    crc = zlib.crc32(payload) & 0xFFFFFFFF
    return payload + struct.pack("<I", crc)


def decode_preset(blob: bytes) -> Tuple[HybridPreset, int]:
    """Verify CRC32 and deserialize a 128-byte binary frame."""
    if len(blob) != 128:
        raise ValueError(f"Expected 128 bytes, got {len(blob)}")
    payload, (crc_read,) = blob[:124], struct.unpack("<I", blob[124:128])
    crc_calc = zlib.crc32(payload) & 0xFFFFFFFF
    if crc_read != crc_calc:
        raise ValueError(f"CRC32 mismatch: file=0x{crc_read:08X} calc=0x{crc_calc:08X}")
    fields = struct.unpack(PRESET_STRUCT_FMT, payload)
    magic = fields[0]
    if magic != MAGIC_PRESET:
        raise ValueError(f"Invalid magic {magic!r}")
    preset = HybridPreset(
        version=fields[1],
        flags=fields[2],
        symbol=fields[3].rstrip(b"\x00").decode("ascii"),
        magic_number=fields[4],
        hurst_trend_th=round(fields[5], 6),
        hurst_mr_th=round(fields[6], 6),
        kalman_q_pos=round(fields[7], 6),
        kalman_q_vel=round(fields[8], 6),
        kalman_r_obs=round(fields[9], 6),
        ewma_lambda=round(fields[10], 6),
        target_ann_vol=round(fields[11], 6),
        kelly_fraction=round(fields[12], 6),
        single_rr_ratio=round(fields[13], 6),
        single_be_trigger_r=round(fields[14], 6),
        single_be_lock_r=round(fields[15], 6),
        ou_halflife_min_bars=round(fields[16], 6),
        ou_halflife_max_bars=round(fields[17], 6),
        dca_z_entry=round(fields[18], 6),
        dca_z_step=round(fields[19], 6),
        dca_lot_mult=round(fields[20], 6),
        dca_skew_gamma=round(fields[21], 6),
        hard_equity_cut_pct=round(fields[22], 6),
        max_spread_points=round(fields[23], 6),
        max_dca_layers=fields[24],
        cooldown_bars=fields[25],
        session_start_hour=fields[26],
        session_end_hour=fields[27],
        gate_required_mask=fields[28],
    )
    return preset, crc_calc


def crc16_ccitt(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if (crc & 0x8000) else (crc << 1)
            crc &= 0xFFFF
    return crc


def build_default_rule_program() -> bytes:
    """Assemble the reference Hybrid Rule-VM bytecode program (.qbc).

    NOTE: The threshold constants embedded in this reference bytecode (0.55, 0.45,
    -1.75, 12.0, 0.50) are ILLUSTRATIVE values drawn from the mathematical
    derivations in docs 03/05/09. They are NOT the optimised operational thresholds.
    Use your own walk-forward optimised values when assembling a production .qbc.
    See doc 18 for the full ISA and docs 03/05/09 for threshold derivation methodology.
    """
    # Labels are resolved via two-pass offset patching.
    code = bytearray()

    def emit(b: bytes) -> None:
        code.extend(b)

    def patch_rel16(patch_pos: int, target_pos: int) -> None:
        rel = target_pos - (patch_pos + 2)
        struct.pack_into("<h", code, patch_pos, rel)

    # 1. Check operational gate bits (0..7) == 0xFF
    emit(b"\x01")  # LOAD_REG_LOW32
    emit(b"\x04" + struct.pack("<I", 0x000000FF))  # PUSH_U32 0xFF
    emit(b"\x10")  # AND_U32
    emit(b"\x04" + struct.pack("<I", 0x000000FF))  # PUSH_U32 0xFF
    emit(b"\x11")  # EQ_U32
    emit(b"\x20")  # JZ -> flat_exit
    jz_ops_fail = len(code)
    emit(b"\x00\x00")

    # 2. Check Equity DD < 12.0%
    emit(b"\x02" + bytes([FEATURES["EQUITY_DD_PCT"]]))
    emit(b"\x03" + struct.pack("<f", 12.0))
    emit(b"\x13")  # CMP_LT_F32
    emit(b"\x20")  # JZ -> flat_exit
    jz_dd_fail = len(code)
    emit(b"\x00\x00")

    # 3. Branch A: Trend Regime (H > 0.55 and KalmanVelNorm > 0.50)
    emit(b"\x02" + bytes([FEATURES["HURST"]]))
    emit(b"\x03" + struct.pack("<f", 0.55))
    emit(b"\x12")  # CMP_GT_F32
    emit(b"\x02" + bytes([FEATURES["KALMAN_VEL_NORM"]]))
    emit(b"\x03" + struct.pack("<f", 0.50))
    emit(b"\x12")  # CMP_GT_F32
    emit(b"\x14")  # AND_BOOL
    emit(b"\x20")  # JZ -> check_dca
    jz_check_dca = len(code)
    emit(b"\x00\x00")

    emit(b"\x30\x01\x01")  # EMIT_INTENT LONG, SINGLE_A
    emit(b"\xFF")          # HALT

    # 4. Branch B: Mean-Reversion DCA (H < 0.45 and Z_SCORE < -1.75)
    check_dca_pos = len(code)
    patch_rel16(jz_check_dca, check_dca_pos)

    emit(b"\x02" + bytes([FEATURES["HURST"]]))
    emit(b"\x03" + struct.pack("<f", 0.45))
    emit(b"\x13")  # CMP_LT_F32
    emit(b"\x02" + bytes([FEATURES["Z_SCORE"]]))
    emit(b"\x03" + struct.pack("<f", -1.75))
    emit(b"\x13")  # CMP_LT_F32
    emit(b"\x14")  # AND_BOOL
    emit(b"\x20")  # JZ -> flat_exit
    jz_dca_fail = len(code)
    emit(b"\x00\x00")

    emit(b"\x30\x01\x02")  # EMIT_INTENT LONG, DCA_B
    emit(b"\xFF")          # HALT

    # 5. Flat exit
    flat_pos = len(code)
    patch_rel16(jz_ops_fail, flat_pos)
    patch_rel16(jz_dd_fail, flat_pos)
    patch_rel16(jz_dca_fail, flat_pos)
    emit(b"\x30\x00\x00")  # EMIT_INTENT FLAT, NONE
    emit(b"\xFF")          # HALT

    code_bytes = bytes(code)
    crc16 = crc16_ccitt(code_bytes)
    header = struct.pack("<4sHH", MAGIC_QBC, len(code_bytes), crc16)
    return header + code_bytes


def disassemble_qbc(blob: bytes) -> List[str]:
    magic, code_len, crc16 = struct.unpack("<4sHH", blob[:8])
    if magic != MAGIC_QBC:
        raise ValueError("Invalid QBC header")
    code = blob[8 : 8 + code_len]
    if crc16_ccitt(code) != crc16:
        raise ValueError("QBC CRC16 mismatch")

    feat_rev = {v: k for k, v in FEATURES.items()}
    lines: List[str] = [f"; QBC1 code_len={code_len}B crc16=0x{crc16:04X}"]
    pc = 0
    while pc < len(code):
        op = code[pc]
        addr = pc
        if op == 0x01:
            lines.append(f"{addr:04X}: LOAD_REG_LOW32")
            pc += 1
        elif op == 0x02:
            fid = code[pc + 1]
            lines.append(f"{addr:04X}: LOAD_FEATURE_F32 {feat_rev.get(fid, fid)}")
            pc += 2
        elif op == 0x03:
            (val,) = struct.unpack_from("<f", code, pc + 1)
            lines.append(f"{addr:04X}: PUSH_F32 {val:.4f}")
            pc += 5
        elif op == 0x04:
            (val,) = struct.unpack_from("<I", code, pc + 1)
            lines.append(f"{addr:04X}: PUSH_U32 0x{val:08X}")
            pc += 5
        elif op == 0x10:
            lines.append(f"{addr:04X}: AND_U32")
            pc += 1
        elif op == 0x11:
            lines.append(f"{addr:04X}: EQ_U32")
            pc += 1
        elif op == 0x12:
            lines.append(f"{addr:04X}: CMP_GT_F32")
            pc += 1
        elif op == 0x13:
            lines.append(f"{addr:04X}: CMP_LT_F32")
            pc += 1
        elif op == 0x14:
            lines.append(f"{addr:04X}: AND_BOOL")
            pc += 1
        elif op == 0x20:
            (rel,) = struct.unpack_from("<h", code, pc + 1)
            lines.append(f"{addr:04X}: JZ -> {pc + 3 + rel:04X} (rel={rel:+d})")
            pc += 3
        elif op == 0x30:
            intent, eng = code[pc + 1], code[pc + 2]
            lines.append(f"{addr:04X}: EMIT_INTENT {INTENTS[intent]} via {ENGINES[eng]}")
            pc += 3
        elif op == 0xFF:
            lines.append(f"{addr:04X}: HALT")
            pc += 1
        else:
            raise ValueError(f"Unknown opcode 0x{op:02X} at {pc}")
    return lines


def execute_qbc(blob: bytes, reg64: int, feat: Dict[str, float]) -> Tuple[str, str]:
    magic, code_len, crc16 = struct.unpack("<4sHH", blob[:8])
    assert magic == MAGIC_QBC
    code = blob[8 : 8 + code_len]
    assert crc16_ccitt(code) == crc16

    stack: List[float | int] = []
    pc = 0
    intent_out, engine_out = "FLAT", "NONE"
    while pc < len(code):
        op = code[pc]
        if op == 0x01:
            stack.append(reg64 & 0xFFFFFFFF)
            pc += 1
        elif op == 0x02:
            fid = code[pc + 1]
            fname = next(k for k, v in FEATURES.items() if v == fid)
            stack.append(float(feat[fname]))
            pc += 2
        elif op == 0x03:
            (val,) = struct.unpack_from("<f", code, pc + 1)
            stack.append(val)
            pc += 5
        elif op == 0x04:
            (val,) = struct.unpack_from("<I", code, pc + 1)
            stack.append(val)
            pc += 5
        elif op == 0x10:
            b, a = int(stack.pop()), int(stack.pop())
            stack.append(a & b)
            pc += 1
        elif op == 0x11:
            b, a = int(stack.pop()), int(stack.pop())
            stack.append(1 if a == b else 0)
            pc += 1
        elif op == 0x12:
            b, a = float(stack.pop()), float(stack.pop())
            stack.append(1 if a > b else 0)
            pc += 1
        elif op == 0x13:
            b, a = float(stack.pop()), float(stack.pop())
            stack.append(1 if a < b else 0)
            pc += 1
        elif op == 0x14:
            b, a = int(stack.pop()), int(stack.pop())
            stack.append(1 if (a and b) else 0)
            pc += 1
        elif op == 0x20:
            (rel,) = struct.unpack_from("<h", code, pc + 1)
            cond = int(stack.pop())
            pc = (pc + 3 + rel) if cond == 0 else (pc + 3)
        elif op == 0x30:
            intent_out = INTENTS[code[pc + 1]]
            engine_out = ENGINES[code[pc + 2]]
            pc += 3
        elif op == 0xFF:
            break
        else:
            raise RuntimeError(f"Invalid opcode 0x{op:02X}")
    return intent_out, engine_out


def format_hex_dump(data: bytes, width: int = 16) -> str:
    rows = []
    for off in range(0, len(data), width):
        chunk = data[off : off + width]
        hex_part = " ".join(f"{b:02X}" for b in chunk).ljust(width * 3 - 1)
        ascii_part = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
        rows.append(f"{off:04X}: {hex_part}  |{ascii_part}|")
    return "\n".join(rows)


def format_bitstream_dump(data: bytes, words_per_line: int = 1) -> str:
    """Render raw 8-bit binary representation grouped into 32-bit little-endian words."""
    rows = []
    for off in range(0, len(data), 4 * words_per_line):
        chunk = data[off : off + 4 * words_per_line]
        bits = " ".join(f"{b:08b}" for b in chunk)
        hex_str = " ".join(f"{b:02X}" for b in chunk)
        rows.append(f"0x{off:04X}: {bits}  [{hex_str}]")
    return "\n".join(rows)


def inspect_ieee754_f32(val: float) -> Dict[str, str]:
    raw_le = struct.pack("<f", val)
    (u32,) = struct.unpack("<I", raw_le)
    bits32 = f"{u32:032b}"
    return {
        "value": f"{val}",
        "le_hex": " ".join(f"{b:02X}" for b in raw_le),
        "u32_hex": f"0x{u32:08X}",
        "ieee754_bits": f"{bits32[0]} | {bits32[1:9]} | {bits32[9:]}",
    }


def trace_qbc(blob: bytes, reg64: int, feat: Dict[str, float]) -> Tuple[str, str, List[str]]:
    magic, code_len, crc16 = struct.unpack("<4sHH", blob[:8])
    assert magic == MAGIC_QBC
    code = blob[8 : 8 + code_len]
    assert crc16_ccitt(code) == crc16
    stack: List[float | int] = []
    traces: List[str] = []
    pc = 0
    intent_out, engine_out = "FLAT", "NONE"
    while pc < len(code):
        op = code[pc]
        addr = pc
        if op == 0x01:
            val = reg64 & 0xFFFFFFFF
            stack.append(val)
            traces.append(f"pc={addr:04X} LOAD_REG_LOW32 -> push 0x{val:08X}")
            pc += 1
        elif op == 0x02:
            fid = code[pc + 1]
            fname = next(k for k, v in FEATURES.items() if v == fid)
            v = float(feat[fname])
            stack.append(v)
            traces.append(f"pc={addr:04X} LOAD_FEATURE_F32 {fname} -> push {v:.4f}")
            pc += 2
        elif op == 0x03:
            (val,) = struct.unpack_from("<f", code, pc + 1)
            stack.append(val)
            traces.append(f"pc={addr:04X} PUSH_F32 {val:.4f}")
            pc += 5
        elif op == 0x04:
            (val,) = struct.unpack_from("<I", code, pc + 1)
            stack.append(val)
            traces.append(f"pc={addr:04X} PUSH_U32 0x{val:08X}")
            pc += 5
        elif op == 0x10:
            b, a = int(stack.pop()), int(stack.pop())
            r = a & b
            stack.append(r)
            traces.append(f"pc={addr:04X} AND_U32 -> 0x{r:08X}")
            pc += 1
        elif op == 0x11:
            b, a = int(stack.pop()), int(stack.pop())
            r = 1 if a == b else 0
            stack.append(r)
            traces.append(f"pc={addr:04X} EQ_U32 -> {r}")
            pc += 1
        elif op == 0x12:
            b, a = float(stack.pop()), float(stack.pop())
            r = 1 if a > b else 0
            stack.append(r)
            traces.append(f"pc={addr:04X} CMP_GT_F32 ({a:.4f} > {b:.4f}) -> {r}")
            pc += 1
        elif op == 0x13:
            b, a = float(stack.pop()), float(stack.pop())
            r = 1 if a < b else 0
            stack.append(r)
            traces.append(f"pc={addr:04X} CMP_LT_F32 ({a:.4f} < {b:.4f}) -> {r}")
            pc += 1
        elif op == 0x14:
            b, a = int(stack.pop()), int(stack.pop())
            r = 1 if (a and b) else 0
            stack.append(r)
            traces.append(f"pc={addr:04X} AND_BOOL -> {r}")
            pc += 1
        elif op == 0x20:
            (rel,) = struct.unpack_from("<h", code, pc + 1)
            cond = int(stack.pop())
            nxt = (pc + 3 + rel) if cond == 0 else (pc + 3)
            traces.append(f"pc={addr:04X} JZ cond={cond} -> pc={nxt:04X}")
            pc = nxt
        elif op == 0x30:
            intent_out = INTENTS[code[pc + 1]]
            engine_out = ENGINES[code[pc + 2]]
            traces.append(f"pc={addr:04X} EMIT_INTENT {intent_out} via {engine_out}")
            pc += 3
        elif op == 0xFF:
            traces.append(f"pc={addr:04X} HALT")
            break
    return intent_out, engine_out, traces


def main() -> None:
    parser = argparse.ArgumentParser(description="Quant Hybrid Preset & Bytecode Codec")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent.parent / "bin")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    preset = HybridPreset()
    preset_bin = encode_preset(preset)
    preset_path = args.out_dir / "xauusd_hybrid_v1.bin"
    preset_path.write_bytes(preset_bin)

    bitstream_str = format_bitstream_dump(preset_bin)
    (args.out_dir / "xauusd_hybrid_v1_bits.txt").write_text(bitstream_str + "\n", encoding="utf-8")

    decoded, crc_val = decode_preset(preset_bin)

    qbc_bin = build_default_rule_program()
    qbc_path = args.out_dir / "rule_program_v1.qbc"
    qbc_path.write_bytes(qbc_bin)

    disasm = disassemble_qbc(qbc_bin)

    sample_cases = [
        (
            "Case 1: Persistent Trend Pullback",
            0x00000000000005FF,
            {"HURST": 0.62, "VAR_RATIO": 1.24, "KALMAN_VEL_NORM": 0.85, "Z_SCORE": -0.40, "OU_HALFLIFE": 22.0, "EWMA_VOL": 0.14, "EQUITY_DD_PCT": 1.8},
        ),
        (
            "Case 2: Mean-Reverting Extreme Z-Score",
            0x00000000000042FF,
            {"HURST": 0.37, "VAR_RATIO": 0.72, "KALMAN_VEL_NORM": -0.15, "Z_SCORE": -2.15, "OU_HALFLIFE": 14.0, "EWMA_VOL": 0.13, "EQUITY_DD_PCT": 3.2},
        ),
        (
            "Case 3: Equity Drawdown Circuit Breaker",
            0x00000000000042FF,
            {"HURST": 0.37, "VAR_RATIO": 0.72, "KALMAN_VEL_NORM": -0.15, "Z_SCORE": -2.40, "OU_HALFLIFE": 14.0, "EWMA_VOL": 0.19, "EQUITY_DD_PCT": 12.5},
        ),
    ]

    ieee_samples = {
        "hurst_trend_th (0.55)": inspect_ieee754_f32(preset.hurst_trend_th),
        "hurst_mr_th (0.45)": inspect_ieee754_f32(preset.hurst_mr_th),
        "ewma_lambda (0.94)": inspect_ieee754_f32(preset.ewma_lambda),
        "dca_z_entry (1.75)": inspect_ieee754_f32(preset.dca_z_entry),
        "dca_skew_gamma (0.18)": inspect_ieee754_f32(preset.dca_skew_gamma),
        "hard_equity_cut_pct (12.0)": inspect_ieee754_f32(preset.hard_equity_cut_pct),
    }

    summary = {
        "preset_file": str(preset_path),
        "preset_bytes": len(preset_bin),
        "preset_crc32": f"0x{crc_val:08X}",
        "preset_decoded": asdict(decoded),
        "ieee754_samples": ieee_samples,
        "qbc_file": str(qbc_path),
        "qbc_bytes": len(qbc_bin),
        "disassembly": disasm,
        "preset_hexdump": format_hex_dump(preset_bin),
        "preset_bitstream_head": bitstream_str.splitlines()[:8],
        "qbc_hexdump": format_hex_dump(qbc_bin),
        "vm_traces": [
            {
                "label": lbl,
                "reg64": f"0x{reg:016X}",
                "reg_low32_bin": f"{reg & 0xFFFFFFFF:032b}",
                "result": execute_qbc(qbc_bin, reg, feats),
                "step_trace": trace_qbc(qbc_bin, reg, feats)[2],
            }
            for lbl, reg, feats in sample_cases
        ],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
