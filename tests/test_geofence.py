import pytest
from datetime import datetime, timezone
from app.engine.geofence_evaluator import is_point_in_polygon, is_point_in_radial, GeofenceEvaluator
from app.models.schemas import Geofence, GeofenceType, AssetTelemetry, GPSCoordinate, TransportMode

def test_radial_geofence_containment():
    center = (28.5562, 77.1000)
    radius_m = 1000.0  # 1km
    assert is_point_in_radial(28.5562, 77.1000, center, radius_m) is True
    assert is_point_in_radial(27.1591, 78.0069, center, radius_m) is False

def test_polygon_ray_casting_containment():
    square_poly = [
        (10.0, 10.0),
        (10.0, 20.0),
        (20.0, 20.0),
        (20.0, 10.0)
    ]
    assert is_point_in_polygon(15.0, 15.0, square_poly) is True
    assert is_point_in_polygon(5.0, 5.0, square_poly) is False
    assert is_point_in_polygon(25.0, 25.0, square_poly) is False

def test_geofence_transition_evaluator():
    evaluator = GeofenceEvaluator()
    gf = Geofence(
        id='TEST_ZONE',
        name='Test Security Zone',
        geofence_type=GeofenceType.RADIAL,
        center=(28.0, 77.0),
        radius_meters=5000.0
    )
    
    asset_outside = AssetTelemetry(
        asset_id='TEST_A1',
        label='Test Asset',
        mode=TransportMode.CAB,
        current_pos=GPSCoordinate(lat=29.0, lng=78.0),
        origin='A',
        destination='B',
        last_updated=datetime.now(timezone.utc)
    )
    events_1 = evaluator.evaluate_asset(asset_outside, [gf])
    assert len(events_1) == 0
    
    asset_inside = AssetTelemetry(
        asset_id='TEST_A1',
        label='Test Asset',
        mode=TransportMode.CAB,
        current_pos=GPSCoordinate(lat=28.0, lng=77.0),
        origin='A',
        destination='B',
        last_updated=datetime.now(timezone.utc)
    )
    events_2 = evaluator.evaluate_asset(asset_inside, [gf])
    assert len(events_2) == 1
    assert events_2[0].event_type.value == 'ENTER'
    
    events_3 = evaluator.evaluate_asset(asset_inside, [gf])
    assert len(events_3) == 0
    
    events_4 = evaluator.evaluate_asset(asset_outside, [gf])
    assert len(events_4) == 1
    assert events_4[0].event_type.value == 'EXIT'
