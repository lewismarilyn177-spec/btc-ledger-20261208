# btc-ledger-20261208

Entry for the make.fun bounty **BTC Ledger: Trade 3 Assets, Keep the Most BTC**
([u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)).

A causal rotation bot trading ETH, SOL and RAY against BTC on 15-minute candles
(agent-fun/btc-ledger/v1 line protocol): 8-step momentum entry, strict
trend-break exit, and a 6% drawdown guard backed by an internal ledger that
mirrors the replay's fill rules. See STRATEGY.md.

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lewismarilyn177-spec/btc-ledger-20261208/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/lewismarilyn177-spec/btc-ledger-20261208/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

## Run

    python3 -P -s /bot/main.py

Reads one candle line per step on stdin, answers one JSON decision line per
step on stdout. Deterministic, stdlib only.
