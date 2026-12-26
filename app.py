import argparse
import csv
import json
import math
from datetime import datetime

def distance(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * math.asin(min(1, math.sqrt(h)))

def summarize(rows):
    points = [(float(r['lat']), float(r['lon']), datetime.fromisoformat(r['timestamp'])) for r in rows]
    if len(points) < 2:
        raise ValueError('At least two points required')
    points.sort(key=lambda p: p[2])
    km = sum((distance(a, b) for a, b in zip(points, points[1:])))
    hours = (points[-1][2] - points[0][2]).total_seconds() / 3600
    if hours <= 0:
        raise ValueError('Trip duration must be positive')
    return {'distance_km': round(km, 3), 'duration_min': round(hours * 60, 2), 'avg_kmh': round(km / hours, 2), 'bounds': [min((p[0] for p in points)), min((p[1] for p in points)), max((p[0] for p in points)), max((p[1] for p in points))]}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('csv')
    a = p.parse_args()
    with open(a.csv, newline='') as f:
        print(json.dumps(summarize(csv.DictReader(f)), indent=2))
