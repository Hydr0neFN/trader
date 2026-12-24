[English](README.md) · **繁體中文**

# trader

我把幾個語言模型串起來，讓它們在模擬帳戶裡挑美股，跑了半年，再跟單純買 SPY 比。125 個交易日下來，機器人 **+7.06%**，SPY **+12.68%**。2026-10-10 我把它收掉了。

> **僅限模擬交易。** 每一筆單都送到 Alpaca 的模擬端點（`paper=True`），不動真錢，也不敢說能賺錢。實驗已經結束，這個 repo 留著當紀錄；姊妹機器人 [DOWTrade](https://github.com/Hydr0neFN/DOWTrade) 也停了。

## 這是實力嗎？

<img src="docs/img/alpha-interval.png" width="760" alt="相對 SPY 的年化 alpha 是 +3.9%，95% 信賴區間 -18.3% 到 +26.1%，跟 0 分不出來">

分不出來。迴歸得到 beta 0.417、alpha 年化 +3.9%、t = 0.35，信賴區間很寬，0 穩穩落在裡面。優勢這麼小，t 值要到 2，得實跑大約 16 年。我停掉它是因為當時能用的 Gemini 額度有限。光看帳面數字，它也輸：夏普值 1.55，SPY 是 2.08；最大回撤倒是比較小（-3.64% 對 -4.49%）。

## 錢從哪裡來

<img src="docs/img/pnl-by-exit.png" width="760" alt="移動停損賺 $15,857，強制停損賠 $12,610，AI 決定的出場是虧的">

損益主要由兩條機械式停損決定。模型自己決定的出場（減碼和全部賣出）兩項都是虧的。完整結果表、資料缺口和心得在 [docs/results.zh-TW.md](docs/results.zh-TW.md)。

## 每 30 分鐘跑一輪

```mermaid
flowchart TD
    D["49 檔大型股：價格與新聞標題"] --> A["分析師：BUY / SELL / HOLD<br/>DeepSeek，其次 agy，再其次 Gemini API"]
    A -- "BUY 或 SELL" --> S["情緒檢查：只擋直接衝突<br/>Hugging Face，其次 Cloudflare"]
    S --> R["風險關卡：Claude"]
    R --> X["Alpaca 模擬下單"]
    P["持有中的部位"] --> K["程式強制執行的停損與移動停損"]
    P --> E["出場分析師，再過 Claude 出場關卡"]
    K --> X
    E --> X
```

股票代碼每 10 檔一批送給分析師，提示詞裡禁止它在沒有新聞標題時自己編新聞。HOLD 根本不會走到 Claude 那一關，所以關卡擋得住不該做的出場，抓不到漏掉的出場。模型、備援順序和開關在 [docs/pipeline.zh-TW.md](docs/pipeline.zh-TW.md)。

## 模型碰不到的部分

停損和現金上限寫在程式裡。下表是 `trader.py` 的預設值；實際運行的機器人用 `.env` 改掉了其中幾項（收掉時手上有 24 個部位）。

<!-- RAILS:START -->
| 防護機制 | 預設值 | 環境變數覆寫 |
|------|---------|--------------|
| 強制停損 | 5% | `STOP_LOSS_PCT` |
| 移動停損（自高點回檔） | 3.5% | `TRAIL_STOP_PCT` |
| 移動停損啟動條件（啟動前所需漲幅） | 3% | `TRAIL_ACTIVATE_PCT` |
| 倉位規模 | 淨值的 2% | `POSITION_SIZE_PCT` |
| 最大同時持倉數 | 8 | `MAX_POSITIONS` |
| 永不動用的現金底線 | $500 | `CASH_RESERVE_USD` |
| 現金裁切後的最小下單金額 | $750 | `MIN_TRADE_USD` |
| 每批股票代碼數 | 10 | `TICKER_BATCH_SIZE` |
| 分析師信心度門檻 | 70% | —（寫死） |
<!-- RAILS:END -->

這張表由 `tools/readme_rails.py` 用 `ast` 從 `trader.py` 產生，`--check` 發現不一致就失敗。手抄的數字很容易跟程式脫節，所以寫了這支工具自動產生。現金防護和移動停損的細節在 [docs/safety-rails.zh-TW.md](docs/safety-rails.zh-TW.md)。

## 上線後抓到的問題

- 情緒檢查原本的備援是四個 Hugging Face 模型。額度一用完，四個一起回 402，所以現在備援換到另一家供應商。
- LLM 輸出降級時沒有警報，整段情緒檢查掛了五天都沒人發現。現在 `healthcheck.py` 會通知。
- 有四個設計讓機器人傾向什麼都不做：失敗就 HOLD、關卡 fail-closed 等等。
- 資料缺口：舊 Pi 在 2026-06-30 到 2026-07-13 中斷過（7 個交易日，部位原封不動），2026-08-26 也沒有執行。

## 怎麼跑

現在沒有排程了。要用自己的模擬帳戶手動跑：

```bash
pip install -r requirements.txt
cp .env.example ~/.env        # fill in your keys
python3 trader.py
```

美東 9:30 到 16:00 以外、或休市日，程式會直接結束。金鑰、cron、healthcheck 和 Flask 儀表板見 [docs/operations.zh-TW.md](docs/operations.zh-TW.md)。

## 授權

MIT，詳見 [LICENSE](LICENSE)。
