# analytics-platform

Streamlit dashboard for TAIFEX institutional futures positioning and the USD/TWD daily open. The live app is on Streamlit Community Cloud. Chart data is read from S3 only.

GitHub: https://github.com/Gordonhosy/taiwan-trading
Cloud entry file: `app.py` on branch `main`.

## App

`streamlit run app.py` opens three pages:

- `pages/0_Main_Page.py` — Home
- `pages/1_Futures.py` — institutional net trading and open interest
- `pages/2_USDTWD.py` — USD/TWD daily open

Shared code is in `utils/`:

- `s3.py` — DuckDB reads of S3 Parquet, plus the refresh-time text files
- `dates.py` — 1W, 1M, 3M, 6M, 1Y presets
- `theme.py` — chart colors

## Data

Nothing in this repo is the chart source. Both pages stop if `TAIFEX_S3_BUCKET` is missing or the S3 read fails.

| Series | S3 path |
|---|---|
| Futures | `s3://<bucket>/taifex/institutional_futures/**/*.parquet` |
| Futures refresh time | `s3://<bucket>/taifex/last_update.txt` |
| USD/TWD | `s3://<bucket>/usdtwd/daily/2024/01/*.parquet` |
| USD/TWD refresh time | `s3://<bucket>/usdtwd/last_update.txt` |

Futures come from https://www.taifex.com.tw/cht/3/futContractsDate. USD/TWD comes from yfinance `USDTWD=X`.

## Local run

```powershell
cd C:\Users\User\analytics-platform
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Put credentials in `.streamlit/secrets.toml` (gitignored) or in the environment:

```toml
TAIFEX_S3_BUCKET = "your-bucket"
TAIFEX_S3_REGION = "ap-southeast-2"
AWS_ACCESS_KEY_ID = "..."
AWS_SECRET_ACCESS_KEY = "..."
```

Run the whole app, not an individual page file.

## Refresh jobs

Both jobs are started by an external cron (cron-job.org) through `workflow_dispatch`. GitHub's built-in schedule is not used.

- `.github/workflows/update-taifex-data.yml` — fetches recent futures days and uploads new Parquet to S3. Manual runs can set `days` (default 7). The sync does not use `--delete`.
- `.github/workflows/update-usdtwd.yml` — refreshes the USD/TWD open and uploads it to S3.

Scripts:

- `scripts/download_historical_institutional.py` — futures extract. Writes scratch files under `data/`, which is gitignored.
- `scripts/update_usdtwd.py` — USD/TWD extract and S3 write. Refuses to overwrite history if the row count shrinks.
- `scripts/test_extract.py` — checks that a TAIFEX page and a yfinance download parse. It does not upload.

See `DEPLOY.md` for Cloud settings and `PROGRESS.md` for the current data state.
