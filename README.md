# GPS Trip Tracker

[![Tests](https://github.com/Ykpern/gps-trip-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/gps-trip-tracker/actions/workflows/tests.yml)

A trip is more than a sequence of coordinates. This tracker reconstructs distance, elapsed time, movement segments and brief stops from synthetic position observations.

## How it works

The geospatial module calculates great-circle distance with the haversine formula and the trip workflow summarizes timestamped points. The independent segment analyzer computes duration and speed between consecutive samples, identifying low-speed intervals as stops.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/gps-trip-tracker.git
cd gps-trip-tracker
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`points` contains latitude/longitude in degrees and ISO timestamps; supply samples chronologically for segment analysis.

| Field | Shape in the fixture |
| --- | --- |
| `points` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "points": [
    {
      "lat": 0,
      "lon": 0,
      "timestamp": "2026-01-01T10:00:00"
    },
    {
      "lat": 0,
      "lon": 0.01,
      "timestamp": "2026-01-01T10:01:00"
    },
    {
      "lat": 0,
      "lon": 0.01,
      "timestamp": "2026-01-01T10:02:00"
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `trip` | Trip distance, duration and geographic bounds | `{"distance_km": 1.112, "duration_min": 2.0, "avg_kmh": 33.36, "bounds": [0.0, 0.0, 0.0, 0.01]}` |
| `stopped_seconds` | Core stop duration | `60.0` |
| `engineering_analysis.max_speed` | Maximum segment speed in km/h | `66.717` |

The `engineering_analysis` section comes from `segment_analyzer.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a stationary point one minute later and compare cumulative distance with stop duration.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`geospatial_math.py`](geospatial_math.py) | Calculate haversine segments. |
| [`trip_report.py`](trip_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`segment_analyzer.py`](segment_analyzer.py) | Identify motion and stop intervals. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Known great-circle distance and a two-point trip summary.

The scenario and `segment_analyzer.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_segment_analyzer.py`](test_segment_analyzer.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['stop_seconds'], 60)
self.assertEqual(len(report['segments']), 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_geospatial_math.py
python test_trip_report.py
python test_server.py
python test_segment_analyzer.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

GPS noise, map matching, elevation and real driving data are not included. Segment speed is an estimate between observations.

A natural next step would be to add GPS accuracy filtering, time-zone normalization, map visualization and live data adapters.
