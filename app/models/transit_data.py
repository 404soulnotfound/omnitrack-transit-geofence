from typing import List, Dict, Any
from app.models.schemas import Location, TransportMode, Geofence, GeofenceType, GeofenceCategory

# Seed Locations (Airports, Major Train Stations, City Hubs, Sport Stadiums/Checkpoints)
SEED_LOCATIONS: List[Location] = [
    # India Transit Corridor
    Location(id='DEL_AIRPORT', name='Indira Gandhi International Airport', code='DEL', lat=28.5562, lng=77.1000, city='New Delhi', country='India', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.METRO, TransportMode.CAB]),
    Location(id='DEL_CENTRAL', name='New Delhi Central Railway Station', code='NDLS', lat=28.6429, lng=77.2195, city='New Delhi', country='India', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB, TransportMode.BUS]),
    Location(id='DEL_CONNAUGHT', name='Connaught Place City Hub', code='CP', lat=28.6315, lng=77.2167, city='New Delhi', country='India', node_type='METRO_STATION', modes=[TransportMode.METRO, TransportMode.CAB, TransportMode.WALK]),
    Location(id='AGRA_CANTT', name='Agra Cantt High-Speed Rail Terminal', code='AGC', lat=27.1591, lng=78.0069, city='Agra', country='India', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.CAB, TransportMode.BUS]),
    Location(id='JAIPUR_JUNCTION', name='Jaipur Junction Rail Station', code='JP', lat=26.9196, lng=75.7878, city='Jaipur', country='India', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.BUS, TransportMode.CAB]),
    Location(id='BOM_AIRPORT', name='Chhatrapati Shivaji Maharaj International Airport', code='BOM', lat=19.0896, lng=72.8656, city='Mumbai', country='India', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.METRO, TransportMode.CAB]),
    Location(id='BOM_CST', name='Chhatrapati Shivaji Terminus', code='CSMT', lat=18.9401, lng=72.8347, city='Mumbai', country='India', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB]),
    Location(id='BOM_BKC', name='Bandra Kurla Complex Business Hub', code='BKC', lat=19.0657, lng=72.8687, city='Mumbai', country='India', node_type='METRO_STATION', modes=[TransportMode.METRO, TransportMode.CAB, TransportMode.WALK]),
    Location(id='BLR_AIRPORT', name='Kempegowda International Airport', code='BLR', lat=13.1986, lng=77.7066, city='Bengaluru', country='India', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.BUS, TransportMode.CAB]),
    Location(id='BLR_CITY', name='Krantivira Sangolli Rayanna Railway Station', code='SBC', lat=12.9784, lng=77.5684, city='Bengaluru', country='India', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB]),
    Location(id='BLR_INDIRANAGAR', name='Indiranagar Urban Hub', code='INDIRA', lat=12.9783, lng=77.6408, city='Bengaluru', country='India', node_type='METRO_STATION', modes=[TransportMode.METRO, TransportMode.CAB, TransportMode.WALK]),

    # Europe High-Speed Rail & Aviation Hubs
    Location(id='LHR_AIRPORT', name='London Heathrow Airport', code='LHR', lat=51.4700, lng=-0.4543, city='London', country='United Kingdom', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB]),
    Location(id='ST_PANCRAS', name='London St Pancras International (Eurostar)', code='STP', lat=51.5314, lng=-0.1261, city='London', country='United Kingdom', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB]),
    Location(id='CDG_AIRPORT', name='Paris Charles de Gaulle Airport', code='CDG', lat=49.0097, lng=2.5479, city='Paris', country='France', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.TRAIN, TransportMode.CAB]),
    Location(id='GARE_DU_NORD', name='Paris Gare du Nord Terminal', code='GDN', lat=48.8809, lng=2.3553, city='Paris', country='France', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB]),
    Location(id='AMS_AIRPORT', name='Amsterdam Schiphol Airport', code='AMS', lat=52.3105, lng=4.7683, city='Amsterdam', country='Netherlands', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.TRAIN, TransportMode.CAB]),

    # North America Corridor
    Location(id='JFK_AIRPORT', name='John F. Kennedy International Airport', code='JFK', lat=40.6413, lng=-73.7781, city='New York', country='USA', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.TRAIN, TransportMode.CAB]),
    Location(id='PENN_STATION', name='New York Penn Station (Amtrak)', code='NYP', lat=40.7505, lng=-73.9934, city='New York', country='USA', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB]),
    Location(id='BOS_AIRPORT', name='Boston Logan International Airport', code='BOS', lat=42.3656, lng=-71.0096, city='Boston', country='USA', node_type='AIRPORT', modes=[TransportMode.FLIGHT, TransportMode.METRO, TransportMode.CAB]),
    Location(id='BOS_SOUTH', name='Boston South Station', code='BOS_S', lat=42.3523, lng=-71.0552, city='Boston', country='USA', node_type='TRAIN_STATION', modes=[TransportMode.TRAIN, TransportMode.METRO, TransportMode.CAB]),

    # Sports Arena & Outdoor Marathon Waypoints
    Location(id='SPORTS_STADIUM_DEL', name='Jawaharlal Nehru Stadium (Marathon Start)', code='JLN', lat=28.5828, lng=77.2344, city='New Delhi', country='India', node_type='WAYPOINT', modes=[TransportMode.RUNNER, TransportMode.CAB, TransportMode.WALK]),
    Location(id='SPORTS_CHECKPOINT_1', name='India Gate Marathon Checkpoint', code='CP_IG', lat=28.6129, lng=77.2295, city='New Delhi', country='India', node_type='WAYPOINT', modes=[TransportMode.RUNNER, TransportMode.WALK]),
    Location(id='SPORTS_CHECKPOINT_2', name='Rashtrapati Bhavan Finish Line', code='CP_RB', lat=28.6143, lng=77.1994, city='New Delhi', country='India', node_type='WAYPOINT', modes=[TransportMode.RUNNER, TransportMode.WALK])
]

# Seed Schedule Edges (Direct Connections with distances, standard costs, durations & CO2)
SEED_SCHEDULE_EDGES = [
    # Delhi Urban Multimodal Interchanges
    {'u': 'DEL_AIRPORT', 'v': 'DEL_CONNAUGHT', 'mode': TransportMode.METRO, 'distance_km': 19.5, 'duration_min': 21.0, 'cost_usd': 0.70, 'co2_kg': 0.50},
    {'u': 'DEL_CONNAUGHT', 'v': 'DEL_CENTRAL', 'mode': TransportMode.METRO, 'distance_km': 2.2, 'duration_min': 5.0, 'cost_usd': 0.25, 'co2_kg': 0.05},
    {'u': 'DEL_CONNAUGHT', 'v': 'DEL_CENTRAL', 'mode': TransportMode.WALK, 'distance_km': 1.8, 'duration_min': 22.0, 'cost_usd': 0.0, 'co2_kg': 0.0},
    {'u': 'DEL_AIRPORT', 'v': 'DEL_CENTRAL', 'mode': TransportMode.CAB, 'distance_km': 18.0, 'duration_min': 45.0, 'cost_usd': 6.50, 'co2_kg': 3.10},

    # Inter-city Rail vs Flight (Delhi - Agra - Jaipur)
    {'u': 'DEL_CENTRAL', 'v': 'AGRA_CANTT', 'mode': TransportMode.TRAIN, 'distance_km': 195.0, 'duration_min': 100.0, 'cost_usd': 14.0, 'co2_kg': 6.8}, # Gatimaan Express
    {'u': 'DEL_CENTRAL', 'v': 'JAIPUR_JUNCTION', 'mode': TransportMode.TRAIN, 'distance_km': 308.0, 'duration_min': 255.0, 'cost_usd': 12.0, 'co2_kg': 10.5},
    {'u': 'DEL_AIRPORT', 'v': 'BOM_AIRPORT', 'mode': TransportMode.FLIGHT, 'distance_km': 1148.0, 'duration_min': 130.0, 'cost_usd': 65.0, 'co2_kg': 292.0},
    {'u': 'DEL_CENTRAL', 'v': 'BOM_CST', 'mode': TransportMode.TRAIN, 'distance_km': 1384.0, 'duration_min': 940.0, 'cost_usd': 38.0, 'co2_kg': 48.4}, # Rajdhani Express
    {'u': 'DEL_AIRPORT', 'v': 'BLR_AIRPORT', 'mode': TransportMode.FLIGHT, 'distance_km': 1740.0, 'duration_min': 165.0, 'cost_usd': 85.0, 'co2_kg': 440.0},

    # Mumbai Urban Legs
    {'u': 'BOM_AIRPORT', 'v': 'BOM_BKC', 'mode': TransportMode.CAB, 'distance_km': 7.5, 'duration_min': 20.0, 'cost_usd': 3.50, 'co2_kg': 1.3},
    {'u': 'BOM_BKC', 'v': 'BOM_CST', 'mode': TransportMode.METRO, 'distance_km': 16.0, 'duration_min': 28.0, 'cost_usd': 0.60, 'co2_kg': 0.4},
    {'u': 'BOM_AIRPORT', 'v': 'BOM_CST', 'mode': TransportMode.CAB, 'distance_km': 22.0, 'duration_min': 55.0, 'cost_usd': 8.0, 'co2_kg': 3.7},

    # Bengaluru Urban Legs
    {'u': 'BLR_AIRPORT', 'v': 'BLR_INDIRANAGAR', 'mode': TransportMode.BUS, 'distance_km': 39.0, 'duration_min': 65.0, 'cost_usd': 3.0, 'co2_kg': 3.4},
    {'u': 'BLR_AIRPORT', 'v': 'BLR_CITY', 'mode': TransportMode.CAB, 'distance_km': 34.0, 'duration_min': 70.0, 'cost_usd': 12.0, 'co2_kg': 5.8},
    {'u': 'BLR_INDIRANAGAR', 'v': 'BLR_CITY', 'mode': TransportMode.METRO, 'distance_km': 8.5, 'duration_min': 18.0, 'cost_usd': 0.40, 'co2_kg': 0.2},

    # International Legs (Eurostar vs Flights)
    {'u': 'LHR_AIRPORT', 'v': 'ST_PANCRAS', 'mode': TransportMode.METRO, 'distance_km': 25.0, 'duration_min': 45.0, 'cost_usd': 7.0, 'co2_kg': 0.6},
    {'u': 'ST_PANCRAS', 'v': 'GARE_DU_NORD', 'mode': TransportMode.TRAIN, 'distance_km': 490.0, 'duration_min': 136.0, 'cost_usd': 110.0, 'co2_kg': 17.1}, # Eurostar High Speed
    {'u': 'LHR_AIRPORT', 'v': 'CDG_AIRPORT', 'mode': TransportMode.FLIGHT, 'distance_km': 348.0, 'duration_min': 80.0, 'cost_usd': 130.0, 'co2_kg': 88.7},
    {'u': 'CDG_AIRPORT', 'v': 'GARE_DU_NORD', 'mode': TransportMode.TRAIN, 'distance_km': 28.0, 'duration_min': 35.0, 'cost_usd': 12.0, 'co2_kg': 1.0},
    {'u': 'LHR_AIRPORT', 'v': 'JFK_AIRPORT', 'mode': TransportMode.FLIGHT, 'distance_km': 5540.0, 'duration_min': 470.0, 'cost_usd': 550.0, 'co2_kg': 1410.0},
    {'u': 'DEL_AIRPORT', 'v': 'LHR_AIRPORT', 'mode': TransportMode.FLIGHT, 'distance_km': 6710.0, 'duration_min': 560.0, 'cost_usd': 680.0, 'co2_kg': 1710.0},

    # US Northeast Corridor (Amtrak Acela vs Shuttle Flight)
    {'u': 'PENN_STATION', 'v': 'BOS_SOUTH', 'mode': TransportMode.TRAIN, 'distance_km': 360.0, 'duration_min': 215.0, 'cost_usd': 95.0, 'co2_kg': 12.6}, # Acela High Speed
    {'u': 'JFK_AIRPORT', 'v': 'BOS_AIRPORT', 'mode': TransportMode.FLIGHT, 'distance_km': 300.0, 'duration_min': 75.0, 'cost_usd': 120.0, 'co2_kg': 76.5},
    {'u': 'JFK_AIRPORT', 'v': 'PENN_STATION', 'mode': TransportMode.TRAIN, 'distance_km': 24.0, 'duration_min': 35.0, 'cost_usd': 10.0, 'co2_kg': 0.8},

    # Sports Marathon Trail
    {'u': 'SPORTS_STADIUM_DEL', 'v': 'SPORTS_CHECKPOINT_1', 'mode': TransportMode.RUNNER, 'distance_km': 3.8, 'duration_min': 18.0, 'cost_usd': 0.0, 'co2_kg': 0.0},
    {'u': 'SPORTS_CHECKPOINT_1', 'v': 'SPORTS_CHECKPOINT_2', 'mode': TransportMode.RUNNER, 'distance_km': 3.2, 'duration_min': 15.0, 'cost_usd': 0.0, 'co2_kg': 0.0}
]

# Seed Geofences (Radial & Complex Polygons for Airport Zones, Stadium Perimeters, and City Sectors)
SEED_GEOFENCES: List[Geofence] = [
    Geofence(
        id='GEO_DEL_AIRPORT',
        name='IGI Airport Restricted Airspace & Terminal Zone',
        geofence_type=GeofenceType.RADIAL,
        category=GeofenceCategory.AIRPORT_ZONE,
        center=(28.5562, 77.1000),
        radius_meters=3500.0,
        color='#EF4444' # Red
    ),
    Geofence(
        id='GEO_CONNAUGHT_PLACE',
        name='Connaught Place Commercial Geofence Ring',
        geofence_type=GeofenceType.RADIAL,
        category=GeofenceCategory.STATION_PERIMETER,
        center=(28.6315, 77.2167),
        radius_meters=1200.0,
        color='#3B82F6' # Blue
    ),
    Geofence(
        id='GEO_MARATHON_CORRIDOR',
        name='Central Vista Marathon Safe Zone (Polygon)',
        geofence_type=GeofenceType.POLYGON,
        category=GeofenceCategory.ATHLETE_CHECKPOINT,
        polygon_coords=[
            (28.6250, 77.2100),
            (28.6250, 77.2450),
            (28.5750, 77.2450),
            (28.5750, 77.2100)
        ],
        color='#10B981' # Green
    ),
    Geofence(
        id='GEO_LONDON_HEATHROW',
        name='London Heathrow Terminal Exclusion Perimeter',
        geofence_type=GeofenceType.RADIAL,
        category=GeofenceCategory.AIRPORT_ZONE,
        center=(51.4700, -0.4543),
        radius_meters=4000.0,
        color='#F59E0B' # Amber
    )
]
