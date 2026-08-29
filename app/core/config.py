from pydantic import BaseModel
from typing import Dict, Any

class Settings(BaseModel):
    PROJECT_NAME: str = 'OmniTrack - Multimodal Transit & Geofence Engine'
    VERSION: str = '1.0.0'
    API_V1_STR: str = '/api'
    
    # Simulator Settings
    SIMULATOR_TICK_SECONDS: float = 1.0
    SIMULATOR_SPEED_MULTIPLIER: float = 30.0  # Speed up time for realistic visual movement in demo
    
    # Default transfer penalties in minutes
    TRANSFER_PENALTIES: Dict[str, float] = {
        'FLIGHT': 90.0,     # Airport security & baggage check-in
        'TRAIN': 15.0,      # Train platform transfer & boarding
        'METRO': 5.0,       # Subway line switch
        'BUS': 10.0,        # Bus terminal transfer
        'CAB': 5.0,         # Ride hail wait time
        'WALK': 0.0
    }
    
    # CO2 Emission factors (kg CO2 per passenger-km)
    CO2_EMISSION_FACTORS: Dict[str, float] = {
        'FLIGHT': 0.255,    # High carbon intensity
        'TRAIN': 0.035,     # Electric high-speed train
        'METRO': 0.025,     # Urban electric subway
        'BUS': 0.089,       # Regional coach
        'CAB': 0.170,       # Gasoline passenger car
        'WALK': 0.000       # Zero emission
    }
    
    # Average cruise speeds (km/h) for heuristic search
    MAX_SPEEDS_KMH: Dict[str, float] = {
        'FLIGHT': 850.0,
        'TRAIN': 280.0,
        'METRO': 60.0,
        'BUS': 70.0,
        'CAB': 50.0,
        'WALK': 5.0,
        'RUNNER': 14.0
    }

settings = Settings()
