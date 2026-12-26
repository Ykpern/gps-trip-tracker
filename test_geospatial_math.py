from geospatial_math import distance, summarize
assert abs(distance((0, 0), (0, 1)) - 111.195) < 0.01
rows = [{'lat': 0, 'lon': 0, 'timestamp': '2026-01-01T10:00:00'}, {'lat': 0, 'lon': 0.01, 'timestamp': '2026-01-01T10:01:00'}]
r = summarize(rows)
assert r['distance_km'] == 1.112 and r['duration_min'] == 1.0
print('2 checks passed')
