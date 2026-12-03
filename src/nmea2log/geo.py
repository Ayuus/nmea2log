"""Great-circle distance, shared by the trip builder (nautical miles) and the geocoder (metres)."""

from __future__ import annotations

import math

EARTH_RADIUS_M = 6_371_000.0
EARTH_RADIUS_NM = 3440.065


def haversine(lat1: float, lon1: float, lat2: float, lon2: float, radius: float) -> float:
    """Distance between two positions (degrees), in the unit of ``radius``."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    return haversine(lat1, lon1, lat2, lon2, EARTH_RADIUS_M)


def distance_nm(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    return haversine(lat1, lon1, lat2, lon2, EARTH_RADIUS_NM)
