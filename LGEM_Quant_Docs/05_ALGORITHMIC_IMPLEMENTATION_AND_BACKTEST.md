# 05. Algorithmic Implementation & Backtesting Protocol

Tài liệu này cung cấp bộ mã nguồn tham chiếu (**Event-Driven State Machine** bằng Python) và khung **PineScript v5** để đưa vào backtest lịch sử hoặc kết nối API sàn giao dịch.

---

## 1. Python Event-Driven Engine (`LGEMEngine`)

```python
from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional, List
import numpy as np
import pandas as pd

class State(Enum):
    S0_IDLE = auto()
    S1_HTF_LP_ARMED = auto()
    S2_SWEEP_DETECTED = auto()
    S3_MSS_FVG_CONFIRMED = auto()
    S4_LIMIT_PENDING = auto()
    S5_POSITION_ACTIVE = auto()

@dataclass
class FVGZone:
    direction: str  # "BULL" or "BEAR"
    top: float
    bottom: float

    @property
    def ce(self) -> float:
        return 0.5 * (self.top + self.bottom)

    @property
    def depth(self) -> float:
        return abs(self.top - self.bottom)

@dataclass
class OrderSignal:
    side: str
    entry_price: float
    stop_loss: float
    tp1: float
    tp2: float
    position_size: float
    rr_ratio: float
    tier: str

class LGEMEngine:
    def __init__(self, risk_pct: float = 0.005, min_rr: float = 2.5, max_daily_dd: float = 0.02):
        self.state = State.S0_IDLE
        self.risk_pct = risk_pct
        self.min_rr = min_rr
        self.max_daily_dd = max_daily_dd
        self.daily_pnl_pct = 0.0
        self.sweep_extreme: Optional[float] = None
        self.sweep_ttl = 0
        self.pending_ttl = 0

    @staticmethod
    def compute_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        tr = np.maximum(
            df["high"] - df["low"],
            np.maximum(
                np.abs(df["high"] - df["close"].shift(1)),
                np.abs(df["low"] - df["close"].shift(1)),
            ),
        )
        return tr.rolling(period).mean()

    @staticmethod
    def compute_body_zscore(df: pd.DataFrame, window: int = 20) -> pd.Series:
        body = np.abs(df["close"] - df["open"])
        mean = body.rolling(window).mean()
        std = body.rolling(window).std().replace(0, 1e-9)
        return (body - mean) / std

    @staticmethod
    def wick_to_body_ratio(row: pd.Series, side: str) -> float:
        body = max(abs(row["close"] - row["open"]), 1e-9)
        if side == "BEAR":
            wick = row["high"] - max(row["open"], row["close"])
        else:
            wick = min(row["open"], row["close"]) - row["low"]
        return wick / body

    @staticmethod
    def find_recent_fvg(df: pd.DataFrame, direction: str, min_depth: float) -> Optional[FVGZone]:
        if len(df) < 3:
            return None
        c1, c3 = df.iloc[-3], df.iloc[-1]
        if direction == "BEAR" and c3["high"] < c1["low"]:
            zone = FVGZone("BEAR", top=c1["low"], bottom=c3["high"])
            return zone if zone.depth >= min_depth else None
        if direction == "BULL" and c3["low"] > c1["high"]:
            zone = FVGZone("BULL", top=c3["low"], bottom=c1["high"])
            return zone if zone.depth >= min_depth else None
        return None

    def evaluate_short_setup(
        self,
        df_ltf: pd.DataFrame,
        lp_high: float,
        lp_low: float,
        equity: float,
        in_killzone: bool,
        news_blackout: bool,
        has_smt: bool = False,
    ) -> Optional[OrderSignal]:
        if self.daily_pnl_pct <= -self.max_daily_dd or not in_killzone or news_blackout:
            self.state = State.S0_IDLE
            return None

        atr_series = self.compute_atr(df_ltf, 14)
        z_series = self.compute_body_zscore(df_ltf, 20)
        atr = float(atr_series.iloc[-1])
        z_body = float(z_series.iloc[-1])
        c = df_ltf.iloc[-1]

        # Step 2: Detect Buy-Side Liquidity Sweep
        wbr = self.wick_to_body_ratio(c, "BEAR")
        tpr = (c["high"] - lp_high) / max(atr, 1e-9)
        if c["high"] > lp_high and c["close"] < lp_high and wbr >= 1.5 and 0.05 <= tpr <= 2.5:
            self.state = State.S2_SWEEP_DETECTED
            self.sweep_extreme = float(c["high"])
            self.sweep_ttl = 0
            return None

        # Step 3: Displacement + MSS + FVG within TTL <= 5 candles
        if self.state == State.S2_SWEEP_DETECTED:
            self.sweep_ttl += 1
            if self.sweep_ttl > 5 or c["close"] > self.sweep_extreme:
                self.state = State.S0_IDLE
                return None

            local_swing_low = float(df_ltf["low"].iloc[-10:-1].min())
            mss_confirmed = c["close"] < local_swing_low
            fvg = self.find_recent_fvg(df_ltf, "BEAR", min_depth=0.25 * atr)

            if mss_confirmed and z_body >= 1.5 and fvg is not None:
                # Premium Filter: FVG midpoint must be > 50% of (sweep_extreme -> c.low)
                eq = 0.5 * (self.sweep_extreme + float(c["low"]))
                if fvg.ce > eq:
                    entry = fvg.ce
                    sl = self.sweep_extreme + 0.1 * atr
                    risk_dist = sl - entry
                    tp1 = entry - 2.0 * risk_dist
                    tp2 = lp_low
                    rr = (entry - tp2) / max(risk_dist, 1e-9)

                    if rr >= self.min_rr:
                        eff_risk = self.risk_pct * (2.0 if has_smt else 1.0)
                        size = (equity * eff_risk) / risk_dist
                        self.state = State.S4_LIMIT_PENDING
                        return OrderSignal(
                            side="SELL",
                            entry_price=round(entry, 5),
                            stop_loss=round(sl, 5),
                            tp1=round(tp1, 5),
                            tp2=round(tp2, 5),
                            position_size=round(size, 4),
                            rr_ratio=round(rr, 2),
                            tier="A+" if has_smt else "A",
                        )
        return None
```

---

## 2. PineScript v5 Signal Skeleton (TradingView)

```pinescript
//@version=5
indicator("LGEM v2.0 - Liquidity Sweep & FVG Detector", overlay=true)

lookback = input.int(20, "HTF Swing Lookback")
minWBR   = input.float(1.5, "Min Wick-to-Body Ratio")
minZ     = input.float(1.5, "Min Displacement Z-Score")

atr14    = ta.atr(14)
lpHigh   = ta.highest(high[1], lookback)
lpLow    = ta.lowest(low[1], lookback)

body     = math.abs(close - open)
bodyMean = ta.sma(body, 20)
bodyStd  = ta.stdev(body, 20)
zBody    = bodyStd > 0 ? (body - bodyMean) / bodyStd : 0

upperWick = high - math.max(open, close)
lowerWick = math.min(open, close) - low
wbrBear   = upperWick / math.max(body, syminfo.mintick)
wbrBull   = lowerWick / math.max(body, syminfo.mintick)

bearSweep = high > lpHigh and close < lpHigh and wbrBear >= minWBR
bullSweep = low < lpLow and close > lpLow and wbrBull >= minWBR

bearFVG   = high < low[2] and (low[2] - high) >= 0.25 * atr14
bullFVG   = low > high[2] and (low - high[2]) >= 0.25 * atr14

plotshape(bearSweep, title="Buy-Side Liq Grab", style=shape.triangledown, location=location.abovebar, color=color.red, size=size.small)
plotshape(bullSweep, title="Sell-Side Liq Grab", style=shape.triangleup, location=location.belowbar, color=color.green, size=size.small)
```

---

## 3. Backtesting & Validation Protocol (Chống Overfitting)

1. **Zero Lookahead Bias:** Mọi điểm `Swing High/Low` bậc $k$ chỉ được xác nhận tại nến $t + k$, tuyệt đối không dùng dữ liệu tương lai tại thời điểm $t$.
2. **Walk-Forward Optimization (WFO):** Chia dữ liệu tối thiểu 3 năm theo tỷ lệ **70% In-Sample / 30% Out-of-Sample** (trượt cửa sổ mỗi 6 tháng).
3. **Transaction Cost Stress Test:** Nhân đôi `Spread + Commission + Slippage` thực tế của sàn để kiểm chứng chiến lược vẫn giữ được $E > +0.20R$.
4. **Monte Carlo Permutation (`10,000` runs):** Trộn ngẫu nhiên thứ tự chuỗi lệnh để kiểm tra Max Drawdown ở phân vị `99%` (`99th Percentile DD < 12%`).
