from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root_index_html():
    response = client.get('/')
    assert response.status_code == 200
    assert 'OMNITRACK' in response.text

def test_api_nodes():
    response = client.get('/api/nodes')
    assert response.status_code == 200
    nodes = response.json()
    assert isinstance(nodes, list)
    assert len(nodes) > 0

def test_api_geofences():
    response = client.get('/api/geofences')
    assert response.status_code == 200
    geofences = response.json()
    assert isinstance(geofences, list)
    assert len(geofences) > 0

def test_api_route_plan_flight():
    payload = {
        'origin_id': 'DEL_AIRPORT',
        'destination_id': 'BOM_AIRPORT',
        'criteria': 'fastest'
    }
    response = client.post('/api/routes/plan', json=payload)
    assert response.status_code == 200
    data = response.json()
    assert 'legs' in data
    assert len(data['legs']) > 0
    assert data['total_duration_minutes'] > 0

def test_api_metrics():
    response = client.get('/api/metrics')
    assert response.status_code == 200
    metrics = response.json()
    assert 'active_assets' in metrics
    assert 'total_geofences' in metrics
