import heapq
import uuid
from typing import Dict, List, Tuple, Optional, Set
import networkx as nx

from app.models.schemas import (
    Location, TransportMode, OptimizationCriteria, 
    RouteLeg, MultimodalRoute, RouteRequest
)
from app.models.transit_data import SEED_LOCATIONS, SEED_SCHEDULE_EDGES
from app.core.config import settings
from app.engine.spatial_index import (
    haversine_distance_km, generate_waypoint_polyline
)

class MultimodalGraphRouter:
    """
    Multi-modal transit graph router implementing custom Time-Dependent A* Search
    with modal transfer overheads and multi-objective cost functions.
    """
    def __init__(self):
        self.locations: Dict[str, Location] = {loc.id: loc for loc in SEED_LOCATIONS}
        self.graph = nx.MultiDiGraph()
        self._build_graph()

    def _build_graph(self):
        # Add Nodes
        for loc in self.locations.values():
            self.graph.add_node(loc.id, data=loc)
            
        # Add Pre-configured edges
        for edge in SEED_SCHEDULE_EDGES:
            u, v = edge['u'], edge['v']
            mode = edge['mode']
            dist = edge['distance_km']
            dur = edge['duration_min']
            cost = edge['cost_usd']
            co2 = edge['co2_kg']
            
            # Forward edge
            self.graph.add_edge(
                u, v,
                mode=mode,
                distance_km=dist,
                duration_min=dur,
                cost_usd=cost,
                co2_kg=co2
            )
            # Bidirectional return edge for symmetrical transit
            self.graph.add_edge(
                v, u,
                mode=mode,
                distance_km=dist,
                duration_min=dur,
                cost_usd=cost,
                co2_kg=co2
            )

    def _calculate_heuristic(self, curr_loc: Location, target_loc: Location, criteria: OptimizationCriteria) -> float:
        """
        Admissible heuristic function h(n) estimating remaining cost to goal.
        Guarantees optimal shortest path find in A*.
        """
        dist_km = haversine_distance_km(curr_loc.lat, curr_loc.lng, target_loc.lat, target_loc.lng)
        
        if criteria == OptimizationCriteria.FASTEST:
            # Travel time at maximum aviation speed (850 km/h) in minutes
            return (dist_km / settings.MAX_SPEEDS_KMH['FLIGHT']) * 60.0
        elif criteria == OptimizationCriteria.CHEAPEST:
            # Underestimate cost at minimum rate ($0.02 / km)
            return dist_km * 0.02
        elif criteria == OptimizationCriteria.ECO:
            # Underestimate CO2 emissions at rail rate (0.035 kg/km)
            return dist_km * settings.CO2_EMISSION_FACTORS['TRAIN']
        return 0.0

    def _get_edge_weight(self, data: Dict, prev_mode: Optional[TransportMode], criteria: OptimizationCriteria) -> Tuple[float, float]:
        """
        Compute edge weight g(n) including intermodal transfer penalties.
        Returns (weight, transfer_penalty_minutes).
        """
        mode = data['mode']
        dur = data['duration_min']
        cost = data['cost_usd']
        co2 = data['co2_kg']
        
        # Calculate transfer penalty when switching transport modes (e.g. Flight check-in, Metro interchange)
        transfer_penalty = 0.0
        if prev_mode is not None and prev_mode != mode:
            transfer_penalty = settings.TRANSFER_PENALTIES.get(mode.value, 5.0)
            
        total_dur = dur + transfer_penalty
        
        if criteria == OptimizationCriteria.FASTEST:
            return total_dur, transfer_penalty
        elif criteria == OptimizationCriteria.CHEAPEST:
            # Include minor penalty for transfer hassle in monetary terms
            return cost + (transfer_penalty * 0.05), transfer_penalty
        elif criteria == OptimizationCriteria.ECO:
            return co2, transfer_penalty
            
        return total_dur, transfer_penalty

    def plan_route(self, request: RouteRequest) -> Optional[MultimodalRoute]:
        origin_id = request.origin_id
        dest_id = request.destination_id
        criteria = request.criteria
        
        if origin_id not in self.locations or dest_id not in self.locations:
            return None
            
        origin_loc = self.locations[origin_id]
        dest_loc = self.locations[dest_id]
        
        if origin_id == dest_id:
            return None
            
        # Priority Queue for A*: (f_score, g_score, current_node_id, current_mode, path_history)
        pq: List[Tuple[float, float, str, Optional[TransportMode], List]] = []
        
        start_h = self._calculate_heuristic(origin_loc, dest_loc, criteria)
        heapq.heappush(pq, (start_h, 0.0, origin_id, None, []))
        
        # Best g_score dictionary: (node_id, mode) -> min_g_score
        best_g: Dict[Tuple[str, Optional[TransportMode]], float] = {}
        
        while pq:
            f_score, g_score, u, prev_mode, path = heapq.heappop(pq)
            
            # Goal reached!
            if u == dest_id:
                return self._assemble_route(origin_loc, dest_loc, criteria, path)
                
            state_key = (u, prev_mode)
            if state_key in best_g and best_g[state_key] < g_score:
                continue
            best_g[state_key] = g_score
            
            # Explore outgoing edges
            for _, v, edge_data in self.graph.out_edges(u, data=True):
                edge_weight, transfer_penalty = self._get_edge_weight(edge_data, prev_mode, criteria)
                tentative_g = g_score + edge_weight
                next_mode = edge_data['mode']
                
                next_state_key = (v, next_mode)
                if next_state_key in best_g and best_g[next_state_key] <= tentative_g:
                    continue
                    
                v_loc = self.locations[v]
                h_score = self._calculate_heuristic(v_loc, dest_loc, criteria)
                new_f = tentative_g + h_score
                new_path = path + [(u, v, edge_data, transfer_penalty)]
                
                heapq.heappush(pq, (new_f, tentative_g, v, next_mode, new_path))
                
        return None

    def _assemble_route(self, origin: Location, destination: Location, criteria: OptimizationCriteria, path: List) -> MultimodalRoute:
        legs: List[RouteLeg] = []
        total_dist = 0.0
        total_dur = 0.0
        total_cost = 0.0
        total_co2 = 0.0
        all_coords: List[Tuple[float, float]] = []
        
        current_time_min = 8 * 60  # Default start 08:00 AM in minutes
        
        for u_id, v_id, edge_data, transfer_penalty in path:
            u_loc = self.locations[u_id]
            v_loc = self.locations[v_id]
            mode = edge_data['mode']
            dist = edge_data['distance_km']
            dur = edge_data['duration_min']
            cost = edge_data['cost_usd']
            co2 = edge_data['co2_kg']
            
            # Calculate time strings
            dep_h, dep_m = divmod(int(current_time_min + transfer_penalty), 60)
            arr_h, arr_m = divmod(int(current_time_min + transfer_penalty + dur), 60)
            dep_str = f"{dep_h % 24:02d}:{dep_m:02d}"
            arr_str = f"{arr_h % 24:02d}:{arr_m:02d}"
            
            # Generate polyline with great-circle curvature
            polyline = generate_waypoint_polyline(u_loc.lat, u_loc.lng, v_loc.lat, v_loc.lng, num_points=12)
            all_coords.extend(polyline)
            
            leg = RouteLeg(
                origin=u_loc,
                destination=v_loc,
                mode=mode,
                distance_km=round(dist, 2),
                duration_minutes=round(dur, 1),
                cost_usd=round(cost, 2),
                co2_kg=round(co2, 2),
                departure_time=dep_str,
                arrival_time=arr_str,
                transfer_penalty_minutes=round(transfer_penalty, 1),
                polyline_coords=polyline
            )
            legs.append(leg)
            
            total_dist += dist
            total_dur += (dur + transfer_penalty)
            total_cost += cost
            total_co2 += co2
            current_time_min += (dur + transfer_penalty)
            
        return MultimodalRoute(
            route_id=str(uuid.uuid4())[:8],
            origin=origin,
            destination=destination,
            criteria=criteria,
            total_distance_km=round(total_dist, 2),
            total_duration_minutes=round(total_dur, 1),
            total_cost_usd=round(total_cost, 2),
            total_co2_kg=round(total_co2, 2),
            legs=legs,
            all_polyline_coords=all_coords
        )
