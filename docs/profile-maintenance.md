# Profile Maintenance & Dynamic Asset Pipeline

## Architecture
The Neural Blueprint GitHub profile uses a 2-job GitHub Actions workflow (`.github/workflows/update-profile-assets.yml`) to generate and publish 6 dynamic SVGs:
- `assets/contributions/city-dark.svg` & `city-light.svg` (via `yoshi389111/github-profile-3d-contrib@v0.8.0`, MIT)
- `assets/contributions/snake-dark.svg` & `snake-light.svg` (via `assets/scripts/generate_snake.py`)
- `assets/analytics/dashboard-dark.svg` & `dashboard-light.svg` (via `assets/scripts/fetch_github_metrics.py` + `generate_analytics.py`)

## Metric Definitions & Inclusion Rules
- **Measurement Period:** Trailing 12 months from `contributionCalendar.weeks`.
- **Eligible Repositories:** Owned, public, non-fork, non-archived repositories (`isArchived == false`).
- **Language Distribution:** Aggregated across all eligible repositories' byte counts before selecting Top 5 + `Other` (represents code volume, not skill proficiency).

## Authentication & Security
- Uses the built-in `GITHUB_TOKEN` (`contents: read` for generation, `contents: write` for publication).
- All staged and downloaded SVGs are validated by `assets/scripts/validate_svgs.py` before committing.

## Local Testing
```bash
python -m unittest assets/scripts/test_pipeline.py -v
```

## Rollback
Revert the automated `github-actions[bot]` commit on the target branch if an unwanted asset update is published.
