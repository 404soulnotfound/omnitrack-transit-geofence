import uuid
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timezone
from app.models.schemas import (
    Geofence, GeofenceType, GeofenceEvent, GeofenceEventType, 
    GPSCoordinate, AssetTelemetry
)
from app.engine.spatial_index import haversine_distance_m

def is_point_in_polygon(lat: float, lng: float, polygon: List[Tuple[float, float]]) -> bool:
    """
    Standard Ray-Casting Algorithm for Point-in-Polygon testing.
    polygon: List of (lat, lng) tuples.
    """
    if not polygon or len(polygon) < 3:
        return False
        
    inside = False
    n = len(polygon)
    p1_lat, p1_lng = polygon[0]
    
    for i in range(1, n + 1):
        p2_lat, p2_lng = polygon[i % n]
        
        # Check if point is between the y-bounds of the edge
        if min(p1_lat, p2_lat) < lat <= max(p1_lat, p2_lat):
            if lng <= max(p1_lng, p2_lng):
                if p1_lat != p2_lat:
                    x_inters = (lat - p1_lat) * (p2_lng - p1_lng) / (p2_lat - p1_lat) + p1_lng
                    if p1_lng == p2_lng or lng <= x_inters:
                        inside = not inside
        p1_lat, p1_lng = p2_lat, p2_lng
        
    return inside

def is_point_in_radial(lat: float, lng: float, center: Tuple[float, float], radius_meters: float) -> bool:
    """Check if point is within circle radius."""
    dist = haversine_distance_m(lat, lng, center[0], center[1])
    return dist <= radius_meters

class GeofenceEvaluator:
    """
    Evaluates real-time asset coordinates against all active geofences,
    tracking state transitions (ENTER, INSIDE, EXIT).
    """
    def __init__(self):
        # Maps (asset_id, geofence_id) -> bool (is_currently_inside)
        self.state_cache: Dict[Tuple[str, str], bool] = {}

    def is_inside(self, lat: float, lng: float, geofence: Geofence) -> bool:
        if not geofence.active:
            return False
            
        if geofence.geofence_type == GeofenceType.RADIAL:
            if geofence.center and geofence.radius_meters:
                return is_point_in_radial(lat, lng, geofence.center, geofence.radius_meters)
            return False
            
        elif geofence.geofence_type == GeofenceType.POLYGON:
            if geofence.polygon_coords:
                return is_point_in_polygon(lat, lng, geofence.polygon_coords)
            return False
            
        return False

    def evaluate_asset(self, asset: AssetTelemetry, geofences: List[Geofence]) -> List[GeofenceEvent]:
        events: List[GeofenceEvent] = []
        lat = asset.current_pos.lat
        lng = asset.current_pos.lng
        
        for gf in geofences:
            if not gf.active:
                continue
                
            state_key = (asset.asset_id, gf.id)
            was_inside = self.state_cache.get(state_key, False)
            currently_inside = self.is_inside(lat, lng, gf)
            
            # Transition: Outside -> Inside (ENTER)
            if not was_inside and currently_inside:
                self.state_cache[state_key] = True
                events.append(GeofenceEvent(
                    event_id=str(uuid.uuid4()),
                    asset_id=asset.asset_id,
                    asset_label=asset.label,
                    geofence_id=gf.id,
                    geofence_name=gf.name,
                    event_type=GeofenceEventType.ENTER,
                    timestamp=datetime.now(timezone.utc),
                    location=asset.current_pos,
                    message=f"🚨 [GEOFENCE ENTER] {asset.label} entered zone '{gf.name}'"
                ))
            # Transition: Inside -> Outside (EXIT)
            elif was_inside and not currently_inside:
                self.state_cache[state_key] = False
                events.append(GeofenceEvent(
                    event_id=str(uuid.uuid4()),
                    asset_id=asset.asset_id,
                    asset_label=asset.label,
                    geofence_id=gf.id,
                    geofence_name=gf.name,
                    event_type=GeofenceEventType.EXIT,
                    timestamp=datetime.now(timezone.utc),
                    location=asset.current_pos,
                    message=f"ℹ️ [GEOFENCE EXIT] {asset.label} exited zone '{gf.name}'"
                ))
                
        return events
