**English** · [繁體中文](README.zh-TW.md)

# trader

I let a chain of language models pick US stocks in a paper account for six months, then compared it with just buying SPY. Over 125 trading days the bot made **+7.06%** and SPY made **+12.68%**. I retired it on 2026-10-10.

> **Paper only.** Every order went to Alpaca's paper endpoint (`paper=True`). No real money, no profitability claim. This repository is the record of an experiment that is over; its sister bot [DOWTrade](https://github.com/Hydr0neFN/DOWTrade) is stopped too.

## Was any of it skill?

<img src="docs/img/alpha-interval.png" width="760" alt="Alpha against SPY is +3.9% a year with a 95% interval from -18.3% to +26.1%, so it cannot be told apart from zero">

No way to tell. The regression gives beta 0.417 and alpha +3.9% a year at t = 0.35, and the interval straddles zero by a wide margin. Showing an edge of that size at t = 2 would take about 16 years of live running. I stopped because only limited Gemini quota was available at the time. On the plain numbers it also trailed: Sharpe 1.55 against SPY's 2.08, with a smaller maximum drawdown (-3.64% against -4.49%).

## Where the money came from

<img src="docs/img/pnl-by-exit.png" width="760" alt="Trailing stops made $15,857, hard stops lost $12,610, and the AI exit decisions lost money">

The two mechanical stops did most of the moving. The exits the models chose (trim and full exit) both came out negative. The full table, the data gaps and the lessons are in [docs/results.md](docs/results.md).

## One run, every 30 minutes

```mermaid
flowchart TD
    D["49 large caps: prices and headlines"] --> A["analyst: BUY / SELL / HOLD<br/>DeepSeek, then agy, then Gemini API"]
    A -- "BUY or SELL" --> S["sentiment: blocks only a direct contradiction<br/>Hugging Face, then Cloudflare"]
    S --> R["risk gate: Claude"]
    R --> X["Alpaca paper order"]
    P["open positions"] --> K["code-enforced hard and trailing stops"]
    P --> E["exit analyst, then Claude exit gate"]
    K --> X
    E --> X
```

The analyst gets the tickers in batches of 10, and a prompt rule forbids it from inventing news when there are no headlines. A HOLD never reaches the Claude gate, so the gate can stop a bad exit but cannot catch a missed one. Models, fallbacks and switches are in [docs/pipeline.md](docs/pipeline.md).

## What the models could not touch

Stops and cash limits are code. These are the defaults in `trader.py`; the running bot overrode some through its `.env` (it ended holding 24 positions).

<!-- RAILS:START -->
| Rail | Default | Env override |
|------|---------|--------------|
| Hard stop-loss | 5% | `STOP_LOSS_PCT` |
| Trailing stop (pullback from peak) | 3.5% | `TRAIL_STOP_PCT` |
| Trailing-stop activation (gain before it arms) | 3% | `TRAIL_ACTIVATE_PCT` |
| Position size | 2% of equity | `POSITION_SIZE_PCT` |
| Max concurrent positions | 8 | `MAX_POSITIONS` |
| Cash floor never spent | $500 | `CASH_RESERVE_USD` |
| Minimum size for a cash-trimmed order | $750 | `MIN_TRADE_USD` |
| Tickers per batch | 10 | `TICKER_BATCH_SIZE` |
| Analyst confidence floor | 70% | — (hardcoded) |
<!-- RAILS:END -->

`tools/readme_rails.py` generates this table from `trader.py` with `ast`; `--check` fails on drift. It replaces hand-copied numbers, which repeatedly went stale. The cash guard and trailing stop are explained in [docs/safety-rails.md](docs/safety-rails.md).

## Faults found in operation

- The sentiment fallback was four Hugging Face models. One empty credit balance returned 402 for all of them, so it now falls back to a different provider.
- With no alert on degraded LLM output, a total sentiment failure went unnoticed for five days. `healthcheck.py` now alerts on it.
- Four things nudged the bot toward doing nothing: HOLD on failure, a gate that fails closed, among others.
- Data gaps: an outage on the old Pi from 2026-06-30 to 2026-07-13 (7 trading days, positions held) and no runs on 2026-08-26.

## Running it

It is no longer scheduled. To run it by hand against your own paper account:

```bash
pip install -r requirements.txt
cp .env.example ~/.env        # fill in your keys
python3 trader.py
```

It exits outside 9:30 to 16:00 ET and on market holidays. Keys, cron, healthcheck and the Flask dashboard are covered in [docs/operations.md](docs/operations.md).

## License

MIT. See [LICENSE](LICENSE).
