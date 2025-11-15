"""
OSRM client for building distance matrices.

Fetches distance data from OSRM /table API, with Haversine fallback
if OSRM is unavailable.
"""

import math
import requests
from typing import List, Dict

from .config import OSRM_BASE_URL


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> int:
    """
    Calculate the great circle distance between two points on Earth.
    Returns distance in meters (as integer).
    """
    # Earth radius in meters
    R = 6371000
    
    # Convert to radians
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    # Haversine formula
    a = (
        math.sin(delta_phi / 2) ** 2 +
        math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance_m = R * c
    return int(distance_m)


def build_distance_matrix(locations: List[Dict]) -> List[List[int]]:
    """
    Build a distance matrix from a list of locations using OSRM.
    
    Args:
        locations: List of dicts with "name", "lat", "lon" keys.
                   locations[0] MUST be the depot (kitchen).
    
    Returns:
        2D list of distances in meters (integers) [i][j].
        Matrix is symmetric: distance[i][j] = distance[j][i].
    """
    n = len(locations)
    
    # Construct coordinate string for OSRM: lon,lat;lon,lat;...
    coords = []
    for loc in locations:
        coords.append(f"{loc['lon']},{loc['lat']}")
    coords_str = ";".join(coords)
    
    # Build OSRM table API URL
    url = f"{OSRM_BASE_URL}/table/v1/driving/{coords_str}?annotations=distance"
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            raise Exception(f"OSRM returned status {response.status_code}")
        
        data = response.json()
        
        if "distances" not in data:
            raise Exception("OSRM response missing 'distances' field")
        
        distances = data["distances"]
        
        if len(distances) != n:
            raise Exception(f"OSRM returned {len(distances)} rows, expected {n}")
        
        # Convert to integer meters (OSRM returns meters as floats)
        matrix = []
        for row in distances:
            if len(row) != n:
                raise Exception(f"OSRM row length mismatch: {len(row)} != {n}")
            matrix.append([int(d) for d in row])
        
        return matrix
        
    except Exception as e:
        # Fallback to Haversine distance
        print(f"⚠️  OSRM unavailable ({e}), falling back to Haversine distance.")
        
        # Build matrix using Haversine formula
        matrix = []
        for i in range(n):
            row = []
            for j in range(n):
                loc_i = locations[i]
                loc_j = locations[j]
                dist = haversine_distance(
                    loc_i["lat"], loc_i["lon"],
                    loc_j["lat"], loc_j["lon"]
                )
                row.append(dist)
            matrix.append(row)
        
        return matrix

