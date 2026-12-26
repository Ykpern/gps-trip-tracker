# GPS Trip Tracker

A trip is more than a sequence of coordinates. This tracker reconstructs distance, elapsed time, movement segments and brief stops from synthetic position observations.

[![Tests](https://github.com/Ykpern/gps-trip-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/gps-trip-tracker/actions/workflows/tests.yml)

## A moving minute followed by a stop

Three equatorial points span two minutes. Only the first interval changes longitude, giving about 1.112 km of travel, one minute stopped and a peak segment speed near 66.717 km/h.

| Measurement | Result | Report field |
| --- | --- | --- |
| Trip distance, duration and geographic bounds | `{"distance_km": 1.112, "duration_min": 2.0, "avg_kmh": 33.36, "bounds": [0.0, 0.0, 0.0, 0.01]}` | `trip` |
| Core stop duration | `60.0` | `stopped_seconds` |
| Maximum segment speed in km/h | `66.717` | `engineering_analysis.max_speed` |

`points` contains latitude/longitude in degrees and ISO timestamps; supply samples chronologically for segment analysis.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `points`: array (3 items; object).

## Distance is not average of speeds

The geospatial module calculates great-circle distance with the haversine formula and the trip workflow summarizes timestamped points. The independent segment analyzer computes duration and speed between consecutive samples, identifying low-speed intervals as stops.

Sum great-circle segment lengths and divide by elapsed trip time for the trip average. Segment speeds remain useful for stop detection because a stationary interval must contribute time but no distance.

### Timestamped segment analysis

The segment analyzer computes distance and speed between adjacent observations, accumulating the time associated with low-speed segments.

```mermaid
flowchart TD
    A["Chronological position samples"] --> B["Select adjacent coordinate pair"]
    B --> C["Calculate timestamp difference"]
    C --> D{"Positive elapsed time?"}
    D -->|No| X["Reject non-increasing timestamps"]
    D -->|Yes| E["Haversine distance"]
    E --> F["Convert distance and duration to km per hour"]
    F --> G{"Speed below stop threshold?"}
    G -->|Yes| H["Add duration to stop time"]
    G -->|No| I["Record moving segment"]
    H --> J["Store segment metrics"]
    I --> J
    J --> K{"Pairs remain?"}
    K -->|Yes| B
    K -->|No| L["Total stop time and maximum segment speed"]
```

## Interpretation limits

GPS noise, map matching, elevation and real driving data are not included. Segment speed is an estimate between observations.

Further work: Add GPS accuracy filtering, time-zone normalization, map visualization and live data adapters.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/gps-trip-tracker.git
cd gps-trip-tracker
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`geospatial_math.py`](geospatial_math.py) | Calculate haversine segments | `distance`, `summarize` |
| [`trip_report.py`](trip_report.py) | Trip and speed report (scenario orchestration) | `base_run`, `run` |
| [`segment_analyzer.py`](segment_analyzer.py) | Identify motion and stop intervals | `analyze` |

## Follow-up experiment

Add a stationary point one minute later and compare cumulative distance with stop duration.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_segment_analyzer.py`](test_segment_analyzer.py) checks the sample invariants, including:

```python
self.assertEqual(report['stop_seconds'], 60)
self.assertEqual(len(report['segments']), 2)
```

Core checks: Known great-circle distance and a two-point trip summary.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_geospatial_math.py
python test_trip_report.py
python test_server.py
python test_segment_analyzer.py
python test_client.py
python test_batch_runner.py
```
