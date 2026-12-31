# Current state

Updated 2026-12-31.

## App

- Entry point is `app.py`. Pages are Home, Futures, and USD/TWD.
- Streamlit Community Cloud runs `app.py` on `main`.
- Local test command is `streamlit run app.py`.
- The old FastAPI showcase, Caddy, ngrok, Docker, and `dashboards/app.py` are gone.

## Data

- Chart data is on S3 only. There is no local Parquet or SQLite fallback.
- `data/` and `tmp_repair/` are gitignored scratch space for the refresh scripts.
- Futures were backfilled through 2026-12-31. 25 Dec had no session. Older S3 files were not replaced.
- USD/TWD daily open was current through 2026-12-31 at the last check.
- Refresh captions are read from `taifex/last_update.txt` and `usdtwd/last_update.txt` on S3.

## Jobs

- Both refresh workflows are `workflow_dispatch` only.
- An external cron is expected to start them. GitHub's built-in schedule is not used.
- Futures dispatch still accepts a `days` input, default 7.
- `scripts/test_extract.py` checks extraction only. It does not upload.

## Dashboard behavior

- Futures date presets are 1W, 1M, 3M, 6M, and 1Y. The default range is the last 30 days.
- Contract names include English tickers, for example `臺股期貨 (TX)`.
- USD/TWD date state is separate from the Futures page.
- The USD/TWD chart title and y-axis are "Open".
