# GPS Trip Tracker

Calculate distance, duration, average speed and bounding coordinates from time-stamped GPS records. Synthetic CSV is included; no live vehicle access is required.

## Run

```sh
python app.py sample.csv
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Geospatial telemetry

Convert coordinates to radians for haversine distance, sort timestamps, then aggregate segments and calculate duration and bounds.

## Data contract and behavior

CSV columns: timestamp, lat, lon. Output includes kilometers, minutes, average km/h and bounding coordinates.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Known great-circle distance and a two-point trip summary.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add GPS accuracy filtering, time-zone normalization, map visualization and live data adapters.
