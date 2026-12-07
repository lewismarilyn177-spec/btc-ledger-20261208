# Strategy — BTC Ledger rotation bot

The bot trades ETH, SOL and RAY against BTC on 15-minute candles quoted in pBTC,
under the agent-fun/btc-ledger/v1 line protocol (one JSON decision per candle line).

## Decision rule (causal, deterministic)

For each asset the bot keeps the last 16 closes it has seen on the wire.

1. **Momentum entry.** When the asset is not held and its 8-step return
   `close[-1] / close[-8] - 1 >= 2%`, it answers `{"action":"buy","pct":20}`
   — 20% of total holdings at the latest close, filled at the next candle's open.
2. **Momentum exit.** When the asset is held and the trend has broken — the
   latest close is below the previous close AND the previous close is at or
   below the 8-step reference close — it answers `{"action":"sell","pct":100}`.
3. **Drawdown guard.** The bot mirrors the replay's fill rules in an internal
   ledger (spend = floor(E x 20/100), quantity = floor(floor(spend x 997/10000)
   x 10^12 / open), proceeds = floor(value x 997/10000)) and tracks the equity
   curve. If equity falls 6% (60,000 ppm) from its peak, it liquidates every
   held position (`sell 100`) and stays in cash until equity recovers to within
   0.1% of the peak. This bounds the worst drawdown, which is half of the score
   (`score = floor(F x (1 - D))`).

## Robustness, not overfitting

- No parameter is fitted to any recorded price series. Every threshold is a
  round number chosen before looking at the practice window's leaderboard.
- The bot decides only from candles it has already received, so it behaves the
  same on the unseen final window; it does not schedule trades from an offline
  optimum of the practice data.
- Orders that never fill (a skipped candle or the last step) expire explicitly;
  the internal ledger keeps its own BTC balance and quantities, so a rejected
  order cannot desynchronize the equity guard.
- The bot is deterministic: no randomness, integer arithmetic only, so two runs
  on the same candles give identical answers on every line.
