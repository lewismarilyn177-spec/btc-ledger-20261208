# BTC Ledger rotation bot — main.py (python3, stdlib only)
# Protocol agent-fun/btc-ledger/v1: one JSON line in per candle, one decision line out.
# Strategy (causal, no fitted prices — momentum rotation with a drawdown guard):
#   - per-asset momentum: 8-step return of closes
#   - enter long when 8-step return >= +2% and not held; buy 20% of total holdings
#   - exit when the last two closes both fall below the 8-step reference close
#   - drawdown guard: equity (tracked by an internal ledger mirroring the replay's fill
#     rules) falling more than 6% from its peak liquidates every position; re-entry only
#     after equity recovers to within 0.1% of the peak.
# Deterministic: no randomness, integer price math only.

import json
import sys

STEP_MS = 15 * 60_000
HOLD = {"action": "hold"}
ENTRY_NUM, ENTRY_DEN = 20, 1000   # ret >= 2% over 8 steps enters
BUY_PCT = 20
DD_GUARD_PPM = 60_000            # 6% drawdown from peak liquidates
DD_RESUME = 999                  # resume when equity >= peak * 999/1000

# per asset: closes (ints, pBTC), held, pending (side, t) or None
assets = {}
sim_btc = 10**12                 # simulated BTC balance
qty = {}                         # asset -> simulated units held (10^-12 units)
pending_spend = {}               # asset -> pBTC reserved by an unfilled buy
peak = 10**12
frozen = False


def snap(asset, t):
    a = assets.get(asset)
    if a is None:
        a = {"closes": [], "held": False, "pending": None}
        assets[asset] = a
    pending = a["pending"]
    if pending is not None and t == pending[1] + STEP_MS:
        a["held"] = pending[0] == "buy"
        a["pending"] = None
    return a


def sim_equity():
    e = sim_btc
    for asset, a in assets.items():
        q = qty.get(asset, 0)
        if q and a["closes"]:
            e += (q * a["closes"][-1]) // 10**12
    return e


def fill_buy(asset, a, open_):
    global sim_btc
    spend = pending_spend.pop(asset, 0)
    if spend and spend <= sim_btc:
        q = (spend * 997) // 10000 * 10**12 // open_
        if q > 0:
            sim_btc -= spend
            qty[asset] = qty.get(asset, 0) + q
        a["held"] = q > 0
    else:
        a["held"] = False


def fill_sell(asset, a, open_):
    global sim_btc
    q = qty.pop(asset, 0)
    if q:
        proceeds = ((q * open_) // 10**12) * 997 // 10000
        sim_btc += proceeds
    a["held"] = False


def decide(line):
    global peak, frozen
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t, open_, close = c.get("asset"), c.get("t"), c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    for p in (open_, close):
        if not (isinstance(p, str) and p.isascii() and p.isdigit() and len(p) <= 20):
            return HOLD
    o, k = int(open_), int(close)
    a = snap(asset, t)

    # settle the pending order at this candle's open (next step, else it never filled)
    if a["pending"] is not None and t == a["pending"][1] + STEP_MS:
        if a["pending"][0] == "buy":
            fill_buy(asset, a, o)
        else:
            fill_sell(asset, a, o)
        a["pending"] = None

    a["closes"].append(k)
    if len(a["closes"]) > 16:
        a["closes"].pop(0)

    # drawdown guard on the simulated ledger
    e = sim_equity()
    if e > peak:
        peak = e
    dd_ppm = ((peak - e) * 10**6) // peak if peak > 0 else 0
    if frozen:
        if peak > 0 and e * 1000 >= peak * DD_RESUME:
            frozen = False
        else:
            return HOLD
    if dd_ppm >= DD_GUARD_PPM:
        frozen = True
        if a["held"]:
            a["pending"] = ("sell", t)
            return {"action": "sell", "pct": 100}
        return HOLD

    closes = a["closes"]
    ret_num = (closes[-1] - closes[-8]) * ENTRY_DEN if len(closes) >= 8 else 0
    ret_den = closes[-8] if len(closes) >= 8 else 1

    if a["held"]:
        if closes[-1] < closes[-2] and closes[-2] <= closes[-8]:
            a["pending"] = ("sell", t)
            return {"action": "sell", "pct": 100}
        return HOLD
    if ret_num >= ENTRY_NUM * ret_den:
        e2 = sim_equity()
        pending_spend[asset] = (e2 * BUY_PCT) // 100
        a["pending"] = ("buy", t)
        return {"action": "buy", "pct": BUY_PCT}
    return HOLD


def main():
    for line in sys.stdin:
        sys.stdout.write(json.dumps(decide(line)) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
