"""Analyze trip segments, calculate segment speed and stop time, and produce a distance and duration breakdown alongside the trip report."""
from datetime import datetime
from geospatial_math import distance, summarize

def base_run(data):
    rows = sorted(data['points'], key=lambda r: r['timestamp'])
    summary = summarize(rows)
    segments = []
    stop = 0
    for a, b in zip(rows, rows[1:]):
        dt = (datetime.fromisoformat(b['timestamp']) - datetime.fromisoformat(a['timestamp'])).total_seconds()
        if dt <= 0:
            raise ValueError('Non-increasing timestamp')
        km = distance((float(a['lat']), float(a['lon'])), (float(b['lat']), float(b['lon'])))
        speed = km * 3600 / dt
        if speed < data.get('stop_kmh', 1):
            stop += dt
        segments.append({'distance_km': round(km, 4), 'speed_kmh': round(speed, 2), 'seconds': dt})
    return {'trip': summary, 'segments': segments, 'stopped_seconds': stop, 'max_segment_kmh': max((s['speed_kmh'] for s in segments))}


from segment_analyzer import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
