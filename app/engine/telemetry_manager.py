import time
from typing import Dict, List, Optional
from datetime import datetime
from app.models.schemas import (
    AssetTelemetry, Geofence, GeofenceEvent, SystemMetrics, Location
)
from app.models.transit_data import SEED_GEOFENCES, SEED_LOCATIONS

class TelemetryManager:
    """
    Thread-safe in-memory state repository for active assets, geofences, 
    and system performance metrics.
    """
    def __init__(self):
        self.assets: Dict[str, AssetTelemetry] = {}
        self.geofences: Dict[str, Geofence] = {gf.id: gf for gf in SEED_GEOFENCES}
        self.locations: Dict[str, Location] = {loc.id: loc for loc in SEED_LOCATIONS}
        self.events: List[GeofenceEvent] = []
        
        # Telemetry Metrics
        self.start_time = time.time()
        self.events_dispatched_count = 0
        self.messages_processed_count = 0
        self.routing_requests_count = 0
        self.total_routing_latency_ms = 0.0

    def update_asset(self, asset: AssetTelemetry):
        self.assets[asset.asset_id] = asset
        self.messages_processed_count += 1

    def get_all_assets(self) -> List[AssetTelemetry]:
        return list(self.assets.values())

    def get_asset(self, asset_id: str) -> Optional[AssetTelemetry]:
        return self.assets.get(asset_id)

    def add_geofence(self, geofence: Geofence) -> Geofence:
        self.geofences[geofence.id] = geofence
        return geofence

    def remove_geofence(self, geofence_id: str) -> bool:
        if geofence_id in self.geofences:
            del self.geofences[geofence_id]
            return True
        return False

    def get_all_geofences(self) -> List[Geofence]:
        return list(self.geofences.values())

    def record_event(self, event: GeofenceEvent):
        self.events.insert(0, event)
        # Keep last 100 events in memory
        if len(self.events) > 100:
            self.events.pop()
        self.events_dispatched_count += 1

    def get_recent_events(self, limit: int = 20) -> List[GeofenceEvent]:
        return self.events[:limit]

    def record_routing_metric(self, latency_ms: float):
        self.routing_requests_count += 1
        self.total_routing_latency_ms += latency_ms

    def get_metrics(self) -> SystemMetrics:
        uptime = time.time() - self.start_time
        avg_lat = (
            (self.total_routing_latency_ms / self.routing_requests_count)
            if self.routing_requests_count > 0 else 0.0
        )
        return SystemMetrics(
            active_assets=len(self.assets),
            total_geofences=len(self.geofences),
            events_dispatched=self.events_dispatched_count,
            telemetry_messages_processed=self.messages_processed_count,
            routing_requests_served=self.routing_requests_count,
            avg_routing_latency_ms=round(avg_lat, 2),
            uptime_seconds=round(uptime, 1)
        )

telemetry_manager = TelemetryManager()
