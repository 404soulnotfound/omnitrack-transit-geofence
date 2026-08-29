import math
from typing import List, Tuple, Dict, Any, Optional

EARTH_RADIUS_KM = 6371.0
EARTH_RADIUS_M = 6371000.0

def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance between two points on earth in kilometers."""
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2.0) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(d_lon / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return EARTH_RADIUS_KM * c

def haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in meters."""
    return haversine_distance_km(lat1, lon1, lat2, lon2) * 1000.0

def calculate_bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate initial compass bearing (heading) in degrees (0 - 360) from point 1 to point 2."""
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    diff_long = math.radians(lon2 - lon1)
    
    x = math.sin(diff_long) * math.cos(lat2_rad)
    y = math.cos(lat1_rad) * math.sin(lat2_rad) - (math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(diff_long))
    initial_bearing = math.atan2(x, y)
    
    initial_bearing = math.degrees(initial_bearing)
    compass_bearing = (initial_bearing + 360.0) % 360.0
    return round(compass_bearing, 2)

def interpolate_coordinates(lat1: float, lon1: float, lat2: float, lon2: float, fraction: float) -> Tuple[float, float]:
    """Interpolate a point at a given fraction (0.0 to 1.0) along a great-circle arc between two coordinates."""
    fraction = max(0.0, min(1.0, fraction))
    
    lat1_r = math.radians(lat1)
    lon1_r = math.radians(lon1)
    lat2_r = math.radians(lat2)
    lon2_r = math.radians(lon2)
    
    d = 2.0 * math.asin(math.sqrt(
        math.sin((lat2_r - lat1_r) / 2.0) ** 2 +
        math.cos(lat1_r) * math.cos(lat2_r) * math.sin((lon2_r - lon1_r) / 2.0) ** 2
    ))
    
    if d == 0:
        return (lat1, lon1)
        
    a = math.sin((1.0 - fraction) * d) / math.sin(d)
    b = math.sin(fraction * d) / math.sin(d)
    
    x = a * math.cos(lat1_r) * math.cos(lon1_r) + b * math.cos(lat2_r) * math.cos(lon2_r)
    y = a * math.cos(lat1_r) * math.sin(lon1_r) + b * math.cos(lat2_r) * math.sin(lon2_r)
    z = a * math.sin(lat1_r) + b * math.sin(lat2_r)
    
    lat = math.atan2(z, math.sqrt(x ** 2 + y ** 2))
    lon = math.atan2(y, x)
    
    return (round(math.degrees(lat), 6), round(math.degrees(lon), 6))

def generate_waypoint_polyline(lat1: float, lon1: float, lat2: float, lon2: float, num_points: int = 15) -> List[Tuple[float, float]]:
    """Generate intermediate waypoints to smoothly render curved great-circle arcs on maps."""
    if num_points <= 2:
        return [(lat1, lon1), (lat2, lon2)]
    
    points = []
    for i in range(num_points):
        frac = i / (num_points - 1)
        points.append(interpolate_coordinates(lat1, lon1, lat2, lon2, frac))
    return points

class SpatialGridIndex:
    """Spatial partition index dividing coordinates into 0.1 degree grid buckets for O(1) candidate filtering."""
    def __init__(self, cell_size_deg: float = 0.1):
        self.cell_size = cell_size_deg
        self.grid: Dict[Tuple[int, int], List[str]] = {}

    def _get_cell_key(self, lat: float, lng: float) -> Tuple[int, int]:
        return (int(math.floor(lat / self.cell_size)), int(math.floor(lng / self.cell_size)))

    def insert(self, entity_id: str, lat: float, lng: float) -> None:
        key = self._get_cell_key(lat, lng)
        if key not in self.grid:
            self.grid[key] = []
        if entity_id not in self.grid[key]:
            self.grid[key].append(entity_id)

    def get_candidates_near(self, lat: float, lng: float, radius_cells: int = 1) -> List[str]:
        center_x, center_y = self._get_cell_key(lat, lng)
        candidates = set()
        for dx in range(-radius_cells, radius_cells + 1):
            for dy in range(-radius_cells, radius_cells + 1):
                cell_key = (center_x + dx, center_y + dy)
                if cell_key in self.grid:
                    candidates.update(self.grid[cell_key])
        return list(candidates)
