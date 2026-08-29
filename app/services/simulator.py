import asyncio
import logging
from datetime import datetime, timezone
from typing import List, Dict, Tuple
from app.models.schemas import (
    AssetTelemetry, GPSCoordinate, TransportMode, Geofence
)
from app.engine.spatial_index import (
    haversine_distance_km, calculate_bearing, interpolate_coordinates
)
from app.engine.geofence_evaluator import GeofenceEvaluator
from app.engine.telemetry_manager import telemetry_manager
from app.services.websocket_manager import ws_manager
from app.core.config import settings

logger = logging.getLogger("omnitrack.simulator")

class SimulatedTrip:
    def __init__(self, asset_id: str, label: str, mode: TransportMode, waypoints: List[Tuple[float, float]], speed_kmh: float, altitude_m: float = 0.0):
        self.asset_id = asset_id
        self.label = label
        self.mode = mode
        self.waypoints = waypoints
        self.speed_kmh = speed_kmh
        self.altitude_m = altitude_m
        
        self.current_leg_idx = 0
        self.progress_on_leg = 0.0  # 0.0 to 1.0
        self.is_completed = False
        self.reverse_direction = False

class AssetSimulator:
    """
    Background simulator generating high-frequency GPS telemetry along realistic
    flight paths, bullet train corridors, and marathon tracks.
    """
    def __init__(self):
        self.evaluator = GeofenceEvaluator()
        self.trips: List[SimulatedTrip] = []
        self._init_seed_trips()
        self.running = False

    def _init_seed_trips(self):
        # 1. Flight: Delhi (DEL) -> Mumbai (BOM)
        self.trips.append(SimulatedTrip(
            asset_id='AI-805',
            label='Air India Flight AI-805 (Boeing 787)',
            mode=TransportMode.FLIGHT,
            waypoints=[(28.5562, 77.1000), (25.5000, 75.8000), (22.3000, 73.2000), (19.0896, 72.8656)],
            speed_kmh=820.0,
            altitude_m=10500.0
        ))
        
        # 2. High-Speed Rail: Gatimaan Express (Delhi Central -> Agra Cantt)
        self.trips.append(SimulatedTrip(
            asset_id='GATIMAAN-12050',
            label='Gatimaan Express (High-Speed Rail)',
            mode=TransportMode.TRAIN,
            waypoints=[(28.6429, 77.2195), (28.4000, 77.3100), (27.8900, 77.6800), (27.1591, 78.0069)],
            speed_kmh=160.0,
            altitude_m=210.0
        ))
        
        # 3. London Heathrow -> Eurostar Paris
        self.trips.append(SimulatedTrip(
            asset_id='BA-304',
            label='British Airways Flight BA-304 (Airbus A320)',
            mode=TransportMode.FLIGHT,
            waypoints=[(51.4700, -0.4543), (50.5000, 0.5000), (49.0097, 2.5479)],
            speed_kmh=650.0,
            altitude_m=7500.0
        ))
        
        # 4. Urban Delhi Cab (Connaught Place -> Airport)
        self.trips.append(SimulatedTrip(
            asset_id='UBER-DL-89',
            label='Uber Premier Sedan (DL-01-A-4421)',
            mode=TransportMode.CAB,
            waypoints=[(28.6315, 77.2167), (28.6100, 77.1800), (28.5800, 77.1400), (28.5562, 77.1000)],
            speed_kmh=48.0,
            altitude_m=215.0
        ))
        
        # 5. Sports Marathon Athlete
        self.trips.append(SimulatedTrip(
            asset_id='RUNNER-042',
            label='Elite Marathoner #42 (Kipchoge Pace)',
            mode=TransportMode.RUNNER,
            waypoints=[(28.5828, 77.2344), (28.6000, 77.2320), (28.6129, 77.2295), (28.6143, 77.1994)],
            speed_kmh=20.5,
            altitude_m=210.0
        ))

    async def start(self):
        self.running = True
        logger.info("Asset Simulator started.")
        while self.running:
            try:
                await self._tick()
            except Exception as e:
                logger.error(f"Error in simulator tick: {e}", exc_info=True)
            await asyncio.sleep(settings.SIMULATOR_TICK_SECONDS)

    async def _tick(self):
        dt_seconds = settings.SIMULATOR_TICK_SECONDS * settings.SIMULATOR_SPEED_MULTIPLIER
        geofences = telemetry_manager.get_all_geofences()
        
        for trip in self.trips:
            waypoints = trip.waypoints
            if len(waypoints) < 2:
                continue
                
            p1 = waypoints[trip.current_leg_idx]
            p2 = waypoints[trip.current_leg_idx + 1]
            
            leg_dist_km = haversine_distance_km(p1[0], p1[1], p2[0], p2[1])
            if leg_dist_km <= 0.001:
                leg_dist_km = 0.01
                
            # Distance covered in this tick
            dist_covered_km = (trip.speed_kmh / 3600.0) * dt_seconds
            step_fraction = dist_covered_km / leg_dist_km
            
            trip.progress_on_leg += step_fraction
            
            if trip.progress_on_leg >= 1.0:
                trip.progress_on_leg = 0.0
                trip.current_leg_idx += 1
                
                # If reached final waypoint, reverse direction for continuous dynamic simulation
                if trip.current_leg_idx >= len(waypoints) - 1:
                    trip.waypoints.reverse()
                    trip.current_leg_idx = 0
                    
                p1 = trip.waypoints[trip.current_leg_idx]
                p2 = trip.waypoints[trip.current_leg_idx + 1]
                
            curr_lat, curr_lng = interpolate_coordinates(p1[0], p1[1], p2[0], p2[1], trip.progress_on_leg)
            heading = calculate_bearing(p1[0], p1[1], p2[0], p2[1])
            
            # Calculate overall trip progress
            total_legs = len(trip.waypoints) - 1
            overall_progress = ((trip.current_leg_idx + trip.progress_on_leg) / total_legs) * 100.0
            
            current_gps = GPSCoordinate(
                lat=curr_lat,
                lng=curr_lng,
                altitude_m=trip.altitude_m,
                speed_kmh=trip.speed_kmh,
                heading_deg=heading,
                timestamp=datetime.now(timezone.utc)
            )
            
            asset_telemetry = AssetTelemetry(
                asset_id=trip.asset_id,
                label=trip.label,
                mode=trip.mode,
                current_pos=current_gps,
                origin=f"Point {p1}",
                destination=f"Point {p2}",
                progress_percent=round(overall_progress, 1),
                status='EN_ROUTE',
                last_updated=datetime.now(timezone.utc)
            )
            
            # 1. Update in-memory telemetry state
            telemetry_manager.update_asset(asset_telemetry)
            
            # 2. Evaluate against all geofences
            events = self.evaluator.evaluate_asset(asset_telemetry, geofences)
            for event in events:
                telemetry_manager.record_event(event)
                # Broadcast geofence alert event
                await ws_manager.broadcast("GEOFENCE_ALERT", event.dict())
                
        # Broadcast full telemetry snapshot to all connected map dashboards
        all_assets = [a.dict() for a in telemetry_manager.get_all_assets()]
        await ws_manager.broadcast("TELEMETRY_UPDATE", all_assets)
        
        # Broadcast real-time system metrics
        metrics = telemetry_manager.get_metrics().dict()
        await ws_manager.broadcast("METRICS_UPDATE", metrics)

    def stop(self):
        self.running = False
        logger.info("Asset Simulator stopped.")

asset_simulator = AssetSimulator()
