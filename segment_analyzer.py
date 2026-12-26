"""Timestamped segment-level motion and stop detection."""

from datetime import datetime
from geospatial_math import distance

def analyze(data):
    points=data["points"]
    segments=[]
    total_stop=0
    for left,right in zip(points,points[1:]):
        start=datetime.fromisoformat(left["timestamp"])
        end=datetime.fromisoformat(right["timestamp"])
        seconds=(end-start).total_seconds()
        if seconds<=0: raise ValueError("Timestamps must increase")
        km=distance((left["lat"],left["lon"]),(right["lat"],right["lon"]))
        speed=km*3600/seconds
        if speed<1: total_stop+=seconds
        segments.append({"distance_km":round(km,5),"speed_kmh":round(speed,3),"seconds":seconds,"stopped":speed<1})
    return {"segments":segments,"stop_seconds":total_stop,"max_speed":max((x["speed_kmh"] for x in segments),default=0)}
