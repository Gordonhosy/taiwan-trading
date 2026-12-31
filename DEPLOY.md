# Deployment

The public app is Streamlit Community Cloud. It is already deployed from this repo.

- Repository: `Gordonhosy/taiwan-trading`
- Branch: `main`
- Main file path: `app.py`
- Workspace: https://share.streamlit.io

Cloud does not store chart data. It reads S3 using secrets set in the app settings.

## Secrets

In the app's **Settings → Secrets**, keep:

```toml
TAIFEX_S3_BUCKET = "your-bucket"
TAIFEX_S3_REGION = "ap-southeast-2"
AWS_ACCESS_KEY_ID = "..."
AWS_SECRET_ACCESS_KEY = "..."
```

The same names are used locally in `.streamlit/secrets.toml`. That file is gitignored. Do not commit keys.

A push to `main` redeploys the app. A change to `requirements.txt` triggers a dependency reinstall. Data updates do not need a redeploy: the pages read S3, with a 5-minute cache.

## Data updates

cron-job.org starts the GitHub workflows. Neither workflow uses GitHub's built-in schedule.

- Futures: `update-taifex-data.yml`, weekday dispatch, `days` default 7. Setup notes are in `.github/WORKFLOW_TRIGGER.md`.
- USD/TWD: `update-usdtwd.yml`, dispatch-only.

To backfill futures by hand: Actions → **Update TAIFEX Data** → Run workflow, and set `days`. The upload sync must not use `--delete`, because the runner only has the days it just fetched.

## What this deploy does not use

Caddy, ngrok, FastAPI, Docker, and `dashboards/app.py` have been removed. Do not set the Cloud main file back to `dashboards/app.py`.
