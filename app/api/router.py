import time
import uuid
from typing import List
from fastapi import APIRouter, HTTPException, Query
from app.models.schemas import (
    RouteRequest, MultimodalRoute, Location, Geofence, 
    GeofenceEvent, AssetTelemetry, TelemetryIngestPayload,
    SystemMetrics, GPSCoordinate
)
from app.engine.graph_router import MultimodalGraphRouter
from app.engine.telemetry_manager import telemetry_manager
from app.services.websocket_manager import ws_manager

router = APIRouter()
graph_router = MultimodalGraphRouter()

@router.get("/nodes", response_model=List[Location])
def get_transit_nodes():
    """Retrieve all registered transit stations, airports, and waypoints."""
    return list(telemetry_manager.locations.values())

@router.post("/routes/plan", response_model=MultimodalRoute)
def plan_multimodal_route(request: RouteRequest):
    """
    Compute an optimal multi-modal journey using Time-Dependent A* Search.
    Supports 'fastest', 'cheapest', and 'eco' optimization criteria.
    """
    start_time = time.time()
    route = graph_router.plan_route(request)
    elapsed_ms = (time.time() - start_time) * 1000.0
    
    telemetry_manager.record_routing_metric(elapsed_ms)
    
    if not route:
        raise HTTPException(
            status_code=404, 
            detail=f"No viable multi-modal route found between '{request.origin_id}' and '{request.destination_id}'"
        )
    return route

@router.get("/geofences", response_model=List[Geofence])
def list_geofences():
    """List all active and custom geofence boundaries."""
    return telemetry_manager.get_all_geofences()

@router.post("/geofences", response_model=Geofence)
def create_geofence(geofence: Geofence):
    """Create a new circular or polygonal geofence."""
    if not geofence.id:
        geofence.id = f"GEO_CUSTOM_{str(uuid.uuid4())[:6]}"
    telemetry_manager.add_geofence(geofence)
    return geofence

@router.delete("/geofences/{geofence_id}")
def delete_geofence(geofence_id: str):
    """Remove a geofence by ID."""
    success = telemetry_manager.remove_geofence(geofence_id)
    if not success:
        raise HTTPException(status_code=404, detail="Geofence not found")
    return {"status": "success", "deleted_id": geofence_id}

@router.get("/telemetry/assets", response_model=List[AssetTelemetry])
def get_active_assets():
    """Get real-time coordinates of all tracked vehicles and assets."""
    return telemetry_manager.get_all_assets()

@router.post("/telemetry/ingest")
async def ingest_manual_gps(payload: TelemetryIngestPayload):
    """
    Manual GPS Telemetry ingestion endpoint for external IoT sensors or hardware.
    """
    gps = GPSCoordinate(
        lat=payload.lat,
        lng=payload.lng,
        altitude_m=payload.altitude_m or 0.0,
        speed_kmh=payload.speed_kmh or 0.0,
        heading_deg=payload.heading_deg or 0.0
    )
    asset = AssetTelemetry(
        asset_id=payload.asset_id,
        label=payload.label or payload.asset_id,
        mode=payload.mode,
        current_pos=gps,
        origin="Manual Ingest",
        destination="N/A",
        progress_percent=0.0,
        status="EN_ROUTE",
        last_updated=gps.timestamp
    )
    telemetry_manager.update_asset(asset)
    return {"status": "ingested", "asset_id": payload.asset_id}

@router.get("/events", response_model=List[GeofenceEvent])
def get_recent_events(limit: int = Query(default=20, le=100)):
    """Retrieve the latest geofence trigger and boundary events."""
    return telemetry_manager.get_recent_events(limit)

@router.get("/metrics", response_model=SystemMetrics)
def get_system_metrics():
    """Get live system throughput, routing latency, and health telemetry."""
    return telemetry_manager.get_metrics()
