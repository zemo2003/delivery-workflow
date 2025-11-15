"""
PyVRP model wrapper for solving vehicle routing problems.

Takes a subset of locations and a distance matrix, returns optimized routes.
"""

from dataclasses import dataclass
from typing import List, Dict
import numpy as np

from pyvrp import ProblemData, VehicleType, Client, Depot
from pyvrp import solve
from pyvrp.stop import MaxRuntime


@dataclass
class RouteSummary:
    """Summary of a single route."""
    route_index: int
    stop_indices: List[int]      # indices into the 'locations' list (excluding depot)
    total_distance_m: int


@dataclass
class VRPResultSummary:
    """Summary of VRP solution."""
    routes: List[RouteSummary]
    total_distance_m: int
    num_unserved_clients: int


def solve_vrp(
    locations: List[Dict],
    distance_matrix: List[List[int]],
    num_vehicles: int,
    max_stops_per_vehicle: int,
    max_runtime_seconds: int = 2,
) -> VRPResultSummary:
    """
    Solve a vehicle routing problem using PyVRP.
    
    Args:
        locations: List of location dicts. locations[0] is depot (kitchen).
        distance_matrix: 2D list of distances in meters [i][j].
        num_vehicles: Number of vehicles (drivers) available.
        max_stops_per_vehicle: Maximum stops per vehicle (capacity).
        max_runtime_seconds: Maximum solver runtime in seconds.
    
    Returns:
        VRPResultSummary with route information.
    """
    if len(locations) < 2:
        # No clients to serve
        return VRPResultSummary(
            routes=[],
            total_distance_m=0,
            num_unserved_clients=0
        )
    
    n = len(locations)
    
    # Convert distance matrix to numpy array
    # PyVRP expects distance and duration matrices
    dist_matrix = np.array(distance_matrix, dtype=int)
    # Use distance as duration (simplified)
    dur_matrix = dist_matrix.copy()
    
    # Build depot
    depot = Depot(
        x=locations[0]["lon"],  # Using lon as x coordinate
        y=locations[0]["lat"],  # Using lat as y coordinate
    )
    
    # Build clients (indices 1..N-1)
    clients = []
    for i in range(1, n):
        client = Client(
            x=locations[i]["lon"],
            y=locations[i]["lat"],
            delivery=[1],  # Each client counts as 1 stop (delivery demand)
            service_duration=0,  # No service time for simplicity
        )
        clients.append(client)
    
    # Build vehicle type
    # Capacity is a sequence - we have one dimension (stops)
    vehicle_type = VehicleType(
        num_available=num_vehicles,
        capacity=[max_stops_per_vehicle],  # Capacity as sequence
    )
    
    # Build ProblemData
    # distance_matrices and duration_matrices must be sequences (one per vehicle type profile)
    data = ProblemData(
        clients=clients,
        depots=[depot],
        vehicle_types=[vehicle_type],
        distance_matrices=[dist_matrix],  # Sequence of matrices (one per profile)
        duration_matrices=[dur_matrix],   # Sequence of matrices (one per profile)
    )
    
    # Solve with PyVRP
    result = solve(data, stop=MaxRuntime(max_runtime_seconds), seed=42)
    
    if result is None or result.best is None or not result.best.is_feasible() or result.best.num_routes == 0:
        # No solution found - all clients unserved
        return VRPResultSummary(
            routes=[],
            total_distance_m=0,
            num_unserved_clients=len(clients)
        )
    
    # Extract routes from solution
    solution = result.best
    routes = []
    total_distance = 0
    served_clients = set()
    
    for route_idx, route in enumerate(solution.routes()):
        
        # Extract stop indices
        # PyVRP routes contain only client visits (depot is implicit)
        stop_indices = []
        route_distance = 0
        
        # Get visits in this route
        visits = list(route)
        if len(visits) > 0:
            # PyVRP route visits are indices into the distance matrix:
            # Index 0 = depot, indices 1..N = clients
            # Our locations: 0=depot, 1..N-1=clients
            # So visit_idx directly maps to location index
            for visit_idx in visits:
                # visit_idx is the location index (1..N for clients)
                location_idx = visit_idx
                stop_indices.append(location_idx)
                served_clients.add(location_idx)
            
            # Calculate route distance
            # Route goes: depot -> visits[0] -> visits[1] -> ... -> visits[-1] -> depot
            if len(visits) > 0:
                # Distance from depot to first client
                route_distance += distance_matrix[0][visits[0]]
                # Distance between consecutive clients
                for k in range(len(visits) - 1):
                    route_distance += distance_matrix[visits[k]][visits[k + 1]]
                # Distance from last client back to depot
                route_distance += distance_matrix[visits[-1]][0]
            
            total_distance += route_distance
            
            routes.append(RouteSummary(
                route_index=route_idx + 1,
                stop_indices=stop_indices,
                total_distance_m=route_distance
            ))
    
    # Count unserved clients
    num_unserved = len(clients) - len(served_clients)
    
    return VRPResultSummary(
        routes=routes,
        total_distance_m=total_distance,
        num_unserved_clients=num_unserved
    )

