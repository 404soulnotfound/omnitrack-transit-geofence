import pytest
from app.engine.graph_router import MultimodalGraphRouter
from app.models.schemas import RouteRequest, OptimizationCriteria

def test_multimodal_graph_initialization():
    router = MultimodalGraphRouter()
    assert len(router.locations) > 0
    assert router.graph.number_of_nodes() > 0
    assert router.graph.number_of_edges() > 0

def test_route_planning_delhi_to_mumbai():
    router = MultimodalGraphRouter()
    req_fastest = RouteRequest(origin_id='DEL_AIRPORT', destination_id='BOM_AIRPORT', criteria=OptimizationCriteria.FASTEST)
    route_fastest = router.plan_route(req_fastest)
    assert route_fastest is not None
    assert route_fastest.total_duration_minutes > 0
    assert len(route_fastest.legs) > 0
    assert route_fastest.legs[0].mode.value == 'FLIGHT'

def test_route_planning_urban_multimodal_interchange():
    router = MultimodalGraphRouter()
    req = RouteRequest(origin_id='DEL_CONNAUGHT', destination_id='DEL_CENTRAL', criteria=OptimizationCriteria.FASTEST)
    route = router.plan_route(req)
    assert route is not None
    assert route.total_distance_km > 0
