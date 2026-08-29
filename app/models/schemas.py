from enum import Enum
from typing import List, Optional, Tuple, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class TransportMode(str, Enum):
    FLIGHT = 'FLIGHT'
    TRAIN = 'TRAIN'
    METRO = 'METRO'
    BUS = 'BUS'
    CAB = 'CAB'
    WALK = 'WALK'
    RUNNER = 'RUNNER'

class OptimizationCriteria(str, Enum):
    FASTEST = 'fastest'
    CHEAPEST = 'cheapest'
    ECO = 'eco'

class Location(BaseModel):
    id: str
    name: str
    code: Optional[str] = None
    lat: float
    lng: float
    city: str
    country: str
    node_type: str = 'STATION'  # AIRPORT, TRAIN_STATION, METRO_STATION, BUS_STOP, WAYPOINT
    modes: List[TransportMode] = []

class GPSCoordinate(BaseModel):
    lat: float
    lng: float
    altitude_m: float = 0.0
    speed_kmh: float = 0.0
    heading_deg: float = 0.0
    timestamp: Optional[datetime] = None

class RouteLeg(BaseModel):
    origin: Location
    destination: Location
    mode: TransportMode
    distance_km: float
    duration_minutes: float
    cost_usd: float
    co2_kg: float
    departure_time: str
    arrival_time: str
    transfer_penalty_minutes: float = 0.0
    polyline_coords: List[Tuple[float, float]] = []  # List of (lat, lng)

class MultimodalRoute(BaseModel):
    route_id: str
    origin: Location
    destination: Location
    criteria: OptimizationCriteria
    total_distance_km: float
    total_duration_minutes: float
    total_cost_usd: float
    total_co2_kg: float
    legs: List[RouteLeg]
    all_polyline_coords: List[Tuple[float, float]] = []

class RouteRequest(BaseModel):
    origin_id: str
    destination_id: str
    criteria: OptimizationCriteria = OptimizationCriteria.FASTEST
    departure_time: Optional[str] = '08:00'

class GeofenceType(str, Enum):
    RADIAL = 'RADIAL'
    POLYGON = 'POLYGON'

class GeofenceCategory(str, Enum):
    AIRPORT_ZONE = 'AIRPORT_ZONE'
    STATION_PERIMETER = 'STATION_PERIMETER'
    ATHLETE_CHECKPOINT = 'ATHLETE_CHECKPOINT'
    CUSTOM = 'CUSTOM'

class Geofence(BaseModel):
    id: str
    name: str
    geofence_type: GeofenceType
    category: GeofenceCategory = GeofenceCategory.CUSTOM
    center: Optional[Tuple[float, float]] = None  # (lat, lng) for radial
    radius_meters: Optional[float] = None        # for radial
    polygon_coords: Optional[List[Tuple[float, float]]] = None  # [(lat, lng), ...]
    color: str = '#3B82F6'
    active: bool = True
    created_at: Optional[datetime] = None

class GeofenceEventType(str, Enum):
    ENTER = 'ENTER'
    INSIDE = 'INSIDE'
    EXIT = 'EXIT'
    SPEED_ALERT = 'SPEED_ALERT'

class GeofenceEvent(BaseModel):
    event_id: str
    asset_id: str
    asset_label: str
    geofence_id: str
    geofence_name: str
    event_type: GeofenceEventType
    timestamp: datetime
    location: GPSCoordinate
    message: str

class AssetTelemetry(BaseModel):
    asset_id: str
    label: str
    mode: TransportMode
    current_pos: GPSCoordinate
    origin: str
    destination: str
    progress_percent: float = 0.0
    status: str = 'EN_ROUTE'  # EN_ROUTE, ARRIVED, DELAYED, STOPPED
    last_updated: datetime

class TelemetryIngestPayload(BaseModel):
    asset_id: str
    label: Optional[str] = None
    mode: Optional[TransportMode] = TransportMode.CAB
    lat: float
    lng: float
    altitude_m: Optional[float] = 0.0
    speed_kmh: Optional[float] = 0.0
    heading_deg: Optional[float] = 0.0

class SystemMetrics(BaseModel):
    active_assets: int
    total_geofences: int
    events_dispatched: int
    telemetry_messages_processed: int
    routing_requests_served: int
    avg_routing_latency_ms: float
    uptime_seconds: float
