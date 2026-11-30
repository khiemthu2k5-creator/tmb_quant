<div align="center">

# ⚡ QM5H — Quant MetaTrader 5 Hybrid

**Stochastic Control Monograph · v1.0 · XAUUSD**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-24%20chapters-blue)](#-documentation-map)
[![MQL5](https://img.shields.io/badge/platform-MetaTrader%205-orange)](https://www.mql5.com)
[![Python](https://img.shields.io/badge/tools-Python%203.10%2B-green)](tools/preset_codec.py)
[![Binary](https://img.shields.io/badge/preset-128--byte%20binary-purple)](bin/xauusd_hybrid_v1.bin)
[![Knowledge](https://img.shields.io/badge/ML--ready-knowledge.jsonl-red)](knowledge/qm5h_v1_knowledge.jsonl)

</div>

---

> A complete open-source **mathematical monograph** for a regime-switching algorithmic trading system on XAUUSD (Gold).  
> Covers the full stack: stochastic SDEs → Kalman filtering → Ornstein–Uhlenbeck inventory control → Fractional Kelly sizing → **128-byte binary preset** → **QBC1 bytecode VM** → MQL5 Expert Advisor architecture.
>
> 🔑 **This is not a plug-and-play EA.** It is a rigorous engineering specification — the mathematical DNA of a production system.

---

## 🔥 Why This Is Different

Most quant repos share either *vague theory* or *raw code*. QM5H shares the **complete specification layer** between them:

| Layer | What's Included |
|---|---|
| **Mathematics** | Full SDE, HJB, Kalman-Bucy, OU MLE derivations with LaTeX |
| **Architecture** | Module-level MQL5 design, O(1) incremental algorithms |
| **Binary Protocol** | 128-byte IEEE-754 preset frame + CRC32, fully documented |
| **Bytecode VM** | QBC1 instruction set, DAG flow, CRC16 integrity |
| **Risk Framework** | CVaR, Risk of Ruin, Fractional Kelly, Equity Guard |
| **Tools** | Python codec + **live browser decoder (zero install)** |
| **ML Dataset** | Structured `knowledge.jsonl` for RAG / fine-tuning |

---

## ⚡ Live Demo — No Install Required

**→ Open [`tools/decoder.html`](tools/decoder.html) in your browser**

Drag & drop any `.bin` preset file to decode all 19 parameters with full IEEE-754 breakdown.  
Drag & drop any `.qbc` bytecode file to disassemble the rule program.  
Run the built-in VM simulator with custom market feature inputs.

```
┌─────────────────────────────────────────────────────────────┐
│  QM5H Binary Decoder Lab                            v1.0    │
│  ┌─────────────────────┐  ┌─────────────────────────────┐  │
│  │  Drop .bin here     │  │  Drop .qbc here             │  │
│  │  → Decode 19 params │  │  → Disassemble bytecode     │  │
│  │  → IEEE-754 bits    │  │  → Run VM simulator         │  │
│  │  → Gate 64-bit map  │  │  → Trace execution          │  │
│  └─────────────────────┘  └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    MKT["📡 Tick / Bar Stream F_t"] --> MIC["Microstructure Filters\nRoll Spread · Kyle λ · EWMA Vol"]
    MIC -->|"Gate Mask ≠ 0xFF"| CB["⛔ Circuit Breaker\nJump Lockout"]
    MIC -->|"Gate OK 0xFF"| REG["Regime Estimator\nHurst R/S + DFA + VR + 2-State HMM"]

    REG -->|"H > 0.55 · P(Trend) dominant"| KLM["Engine A\n2-State Kalman + NIS χ² + Optimal Stopping"]
    REG -->|"H < 0.45 · ADF OK · t½ bounded"| OU["Engine B\nOU MLE + Convex Z-Score Grid + HJB Skew TP"]
    REG -->|"High Entropy / Random Walk"| FLAT["⏸ FLAT\nZero Exposure"]

    KLM --> ARB["Stochastic Hybrid Automaton\nFractional Kelly · Vol Targeting"]
    OU  --> ARB

    ARB --> VM["QBC1 Bytecode VM\n64-bit Gate Register · Rule Program"]
    VM  -->|"EMIT_INTENT LONG/SHORT"| EXE["MT5 Execution Layer\nAtomic SL/TP · Ratchet Trail · DCA Basket"]
    VM  -->|"EMIT_INTENT FLAT"| FLAT

    EXE --> RISK["Risk Guard\nCVaR · Equity Cut · Drawdown Monitor"]
    RISK -->|"Kill Switch"| FLAT

    style MKT fill:#1f6feb,color:#fff
    style ARB fill:#238636,color:#fff
    style VM  fill:#6e40c9,color:#fff
    style RISK fill:#da3633,color:#fff
    style FLAT fill:#21262d,color:#8b949e
```

---

## 📚 Documentation Map

| # | Document | Topics |
|---|----------|--------|
| 01 | [Architecture Overview](01_architecture_overview.md) | Regime-switching SDE, Fractional BM, Lévy jumps, system overview |
| 02 | [Math: Win-Rate vs Tail Risk](02_math_winrate_vs_tail_risk.md) | Kelly criterion, CVaR, ruin probability, expectancy |
| 03 | [Market Regime Classifier](03_market_regime_classifier.md) | Hurst R/S + DFA, Variance Ratio, 2-State HMM |
| 04 | [Glossary & Conventions](04_glossary_and_conventions.md) | Notation, units, symbol conventions |
| 05 | [Kalman Filter State Estimation](05_kalman_filter_state_estimation.md) | Joseph-form Kalman, NIS χ² gating, discrete Euler–Maruyama |
| 06 | [Single Order Entry & SL/TP](06_single_order_entry_and_sl_tp.md) | Optimal stopping, Kalman signal, atomic order placement |
| 07 | [Breakeven & Trailing Dynamics](07_breakeven_and_trailing_dynamics.md) | Ratchet trailing, breakeven lock, R-multiple logic |
| 08 | [Microstructure & Session Filters](08_microstructure_session_spread_filters.md) | Roll spread, Kyle λ, Amihud illiquidity, session gates |
| 09 | [OU Mean Reversion & Half-Life](09_ou_mean_reversion_and_halflife.md) | Ornstein–Uhlenbeck MLE, ADF test, AR(1) OLS O(1) |
| 10 | [Nonlinear Z-Score DCA Grid](10_nonlinear_zscore_dca_grid.md) | Convex Z-score grid, lot progression, anti-martingale |
| 11 | [Inventory Skew TP & Lot Sizing](11_inventory_skew_tp_and_lot_sizing.md) | HJB Avellaneda–Stoikov, basket TP, skew coefficient γ |
| 12 | [Risk of Ruin, CVaR & Equity Guard](12_risk_of_ruin_cvar_equity_guard.md) | Ruin probability, CVaR(95%), hard equity cut |
| 13 | [Hybrid Arbiter State Machine](13_hybrid_arbiter_state_machine.md) | Stochastic hybrid automaton, engine switching logic |
| 14 | [Fractional Kelly Vol Targeting](14_fractional_kelly_vol_targeting.md) | Quarter-Kelly, Merton fraction, annualised vol targeting |
| 15 | [Volatility Circuit Breaker](15_volatility_circuit_breaker.md) | EWMA vol spike detector, lockout mechanism |
| 16 | [Bitfield Gate Register](16_bitfield_gate_register.md) | 64-bit gate register, bitmask algebra, bit semantics |
| 17 | [Binary Preset Spec](17_binary_preset_spec.md) | IEEE-754 binary32, 128-byte frame layout, GF(2) CRC32 |
| 18 | [Rule Bytecode ISA](18_rule_bytecode_isa.md) | QBC1 instruction set, stack machine, DAG termination proof |
| 19 | [Hex Dump & Decoder Guide](19_hex_dump_and_decoder_guide.md) | Full 1024-bit stream, IEEE-754 decomposition, VM traces |
| 20 | [MQL5 Module Architecture](20_mql5_module_architecture.md) | O(1) Welford, ring buffer, module layout, OnTick() design |
| 21 | [Walk-Forward & Monte Carlo DSR](21_walk_forward_monte_carlo_dsr.md) | WFE ratio, Deflated Sharpe, Monte Carlo path simulation |
| 22 | [Forward Test & VPS Checklist](22_forward_test_and_vps_checklist.md) | Deployment checklist, VPS specs, live monitoring |
| 23 | [Failure Modes & Postmortem](23_failure_modes_and_postmortem.md) | Known failure patterns, postmortem template |
| 24 | [Risk Disclaimer & Release Notes](24_risk_disclaimer_and_release_notes.md) | Legal disclaimer, v1.0 release notes |

---

## 🧠 ML Knowledge Base

**[`knowledge/qm5h_v1_knowledge.jsonl`](knowledge/qm5h_v1_knowledge.jsonl)**

A structured instruction-tuning dataset derived from the full 24-chapter monograph.  
Import directly into your AI assistant, RAG pipeline, or fine-tuning workflow to build a QM5H-aware trading bot assistant.

```bash
# Compatible with Alpaca / OpenAI fine-tune / LangChain / LlamaIndex
wc -l knowledge/qm5h_v1_knowledge.jsonl   # ~80 curated Q&A pairs
```

Format:
```json
{
  "instruction": "Explain the Kalman filter noise covariance parameters in QM5H.",
  "output": "QM5H uses a 2-state discrete Kalman filter with three noise params...",
  "source": "05_kalman_filter_state_estimation.md",
  "tags": ["kalman", "noise", "covariance"]
}
```

---

## 🚀 Quick Start

### 1. Decode an existing preset
```bash
# Browser (zero install)
open tools/decoder.html   # then drag .bin / .qbc files

# Python
cd tools
python preset_codec.py --decode ../bin/xauusd_hybrid_v1.bin
```

### 2. Create your own preset
```python
from tools.preset_codec import HybridPreset, encode_preset

preset = HybridPreset(
    symbol="XAUUSD",
    magic_number=12345678,
    hurst_trend_th=0.55,   # derive from your walk-forward
    # ... set all 19 params from your optimisation
)
binary = encode_preset(preset)
open("my_preset.bin", "wb").write(binary)
```

### 3. Load in MT5
```mql5
// In OnInit():
CBinaryConfig config;
if (!config.Load("my_preset.bin")) return INIT_FAILED;
// All 19 params decoded, CRC32 verified, Bytecode VM ready
```

---

## 📁 Repository Structure

```
qm5h-docs/
├── 01–24 *.md              # 24-chapter mathematical monograph
├── bin/
│   ├── xauusd_hybrid_v1.bin     # 128-byte reference preset (params zeroed in codec)
│   ├── xauusd_hybrid_v1_bits.txt # 1024-bit annotated dump
│   └── rule_program_v1.qbc      # QBC1 compiled rule program
├── tools/
│   ├── preset_codec.py          # Python encoder / decoder / VM simulator
│   ├── decoder.html             # ⭐ Interactive browser decoder (no install)
│   └── requirements.txt
└── knowledge/
    └── qm5h_v1_knowledge.jsonl  # ML-ready Q&A dataset
```

---

## ⚠️ Important Notes

> [!WARNING]
> The **optimised parameter values** for `hurst_trend_th`, `kelly_fraction`, `dca_z_entry`, and all 19 preset fields are **not published** in this repository. The `.bin` reference file ships with zeroed defaults. You must derive your own parameters via walk-forward optimisation on your broker's tick data (see doc 21).

> [!CAUTION]
> **This is not financial advice.** Algorithmic trading involves substantial risk of loss. Live-trade only after completing the full checklist in doc 22. See doc 24 for the full risk disclaimer.

> [!NOTE]
> The MQL5 source code (`.mq5` / `.mqh` files) is not included. This monograph specifies **what to build** with full mathematical precision. The module interface is documented in doc 20.

---

## 📄 License

MIT License — © 2026 QM5H Project

You are free to use, study, and build upon this monograph. Attribution appreciated.  
The binary preset format and QBC1 bytecode ISA are open specifications.

---

<div align="center">

**Built with** stochastic calculus, too much coffee, and genuine respect for market microstructure.

⭐ Star this repo if the monograph helped you think more rigorously about algorithmic trading.

</div>
