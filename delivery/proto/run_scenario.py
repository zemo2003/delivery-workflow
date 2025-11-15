"""
CLI entry point for running logistics scenarios.

Usage:
    python -m delivery.proto.run_scenario small_off_peak
    python -m delivery.proto.run_scenario over_capacity
    python -m delivery.proto.run_scenario peak_with_vips
"""

import sys
from typing import Dict

from .config import (
    KITCHEN_COORDS,
    OFF_PEAK_DEFAULT_NUM_DRIVERS,
    PEAK_DEFAULT_NUM_DRIVERS,
    PEAK_VIP_NUM_DRIVERS,
    MAX_STOPS_PER_DRIVER,
    OFF_PEAK_MODE,
    PEAK_MODE,
)
from .scenarios import (
    small_off_peak_scenario,
    over_capacity_off_peak_scenario,
    peak_with_vips_scenario,
)
from .allocation import split_orders_by_mode, Order
from .osrm_client import build_distance_matrix
from .vrp_model import solve_vrp


def print_header(scenario_name: str, mode: str, orders: list):
    """Print scenario header information."""
    num_vips = sum(1 for o in orders if o.is_vip)
    print("=" * 70)
    print(f"SCENARIO: {scenario_name}")
    print("=" * 70)
    print(f"Mode: {mode}")
    print(f"Total orders: {len(orders)}")
    print(f"VIP orders: {num_vips}")
    print(f"Non-VIP orders: {len(orders) - num_vips}")
    print()


def print_allocation_summary(in_house: list, outsourced: list, stats: dict):
    """Print allocation summary."""
    print("=" * 70)
    print("ALLOCATION SUMMARY")
    print("=" * 70)
    print(f"Total orders: {len(in_house) + len(outsourced)}")
    print()
    print(f"In-house orders: {stats['num_in_house']}")
    print(f"  - VIP: {stats['num_vip_in_house']}")
    print(f"  - Non-VIP: {stats['num_non_vip_in_house']}")
    print()
    print(f"Outsourced orders: {stats['num_outsourced']}")
    print(f"  - VIP: {stats['num_vip_outsourced']}")
    print(f"  - Non-VIP: {stats['num_non_vip_outsourced']}")
    print()
    
    # Show example orders
    if in_house:
        print("Example in-house orders:")
        for order in in_house[:5]:
            vip_label = " [VIP]" if order.is_vip else ""
            print(f"  - {order.name} (ID: {order.id}){vip_label}")
        if len(in_house) > 5:
            print(f"  ... and {len(in_house) - 5} more")
        print()
    
    if outsourced:
        print("Example outsourced orders:")
        for order in outsourced[:5]:
            vip_label = " [VIP]" if order.is_vip else ""
            print(f"  - {order.name} (ID: {order.id}){vip_label}")
        if len(outsourced) > 5:
            print(f"  ... and {len(outsourced) - 5} more")
        print()


def print_vrp_results(
    scenario_name: str,
    mode: str,
    in_house_orders: list,
    vrp_result,
    num_vehicles: int,
):
    """Print VRP routing results."""
    print("=" * 70)
    print(f"VRP RESULT (scenario: {scenario_name})")
    print("=" * 70)
    print(f"Mode: {mode}")
    print(f"Drivers available: {num_vehicles}")
    print(f"Max stops/driver: {MAX_STOPS_PER_DRIVER}")
    print()
    
    if not in_house_orders:
        print("No in-house orders to route.")
        return
    
    if not vrp_result.routes:
        print("No routes generated (all orders unserved).")
        print(f"Unserved clients: {vrp_result.num_unserved_clients}")
        return
    
    print("In-house Routes:")
    print()
    
    # Build location list for reference (depot + orders)
    locations = [
        {
            "name": KITCHEN_COORDS["name"],
            "lat": KITCHEN_COORDS["lat"],
            "lon": KITCHEN_COORDS["lon"],
        }
    ]
    for order in in_house_orders:
        locations.append({
            "name": order.name,
            "lat": order.lat,
            "lon": order.lon,
        })
    
    for route in vrp_result.routes:
        route_distance_km = route.total_distance_m / 1000.0
        print(f"  Route {route.route_index} – total {route_distance_km:.2f} km:")
        
        # Build route string
        route_stops = ["Kitchen"]
        for stop_idx in route.stop_indices:
            # stop_idx is 1-based in our locations list (0 is depot)
            if 1 <= stop_idx < len(locations):
                route_stops.append(locations[stop_idx]["name"])
        route_stops.append("Kitchen")
        
        print(f"    {' -> '.join(route_stops)}")
        print()
    
    if vrp_result.num_unserved_clients > 0:
        print(f"Unserved (in-house capacity overflow - still outsourced):")
        print(f"  {vrp_result.num_unserved_clients} client(s)")
        print()
    
    total_distance_km = vrp_result.total_distance_m / 1000.0
    print(f"Total in-house distance: {total_distance_km:.2f} km")
    print()


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python -m delivery.proto.run_scenario <scenario_name>")
        print()
        print("Available scenarios:")
        print("  - small_off_peak")
        print("  - over_capacity")
        print("  - peak_with_vips")
        sys.exit(1)
    
    scenario_name = sys.argv[1]
    
    # Get scenario data
    scenario_map = {
        "small_off_peak": small_off_peak_scenario,
        "over_capacity": over_capacity_off_peak_scenario,
        "peak_with_vips": peak_with_vips_scenario,
    }
    
    if scenario_name not in scenario_map:
        print(f"Unknown scenario: {scenario_name}")
        print(f"Available: {', '.join(scenario_map.keys())}")
        sys.exit(1)
    
    scenario_data = scenario_map[scenario_name]()
    mode = scenario_data["mode"]
    orders = scenario_data["orders"]
    
    # Print header
    print_header(scenario_name, mode, orders)
    
    # Split orders by mode
    in_house_orders, outsourced_orders, stats = split_orders_by_mode(
        orders=orders,
        mode=mode,
        off_peak_num_drivers=OFF_PEAK_DEFAULT_NUM_DRIVERS,
        peak_num_drivers=PEAK_DEFAULT_NUM_DRIVERS,
        peak_vip_num_drivers=PEAK_VIP_NUM_DRIVERS,
        max_stops_per_driver=MAX_STOPS_PER_DRIVER,
    )
    
    # Print allocation summary
    print_allocation_summary(in_house_orders, outsourced_orders, stats)
    
    # If we have in-house orders, solve VRP
    if in_house_orders:
        # Build locations list (depot + in-house orders)
        locations = [
            {
                "name": KITCHEN_COORDS["name"],
                "lat": KITCHEN_COORDS["lat"],
                "lon": KITCHEN_COORDS["lon"],
            }
        ]
        for order in in_house_orders:
            locations.append({
                "name": order.name,
                "lat": order.lat,
                "lon": order.lon,
            })
        
        # Build distance matrix
        print("Building distance matrix...")
        distance_matrix = build_distance_matrix(locations)
        print("Distance matrix built.")
        print()
        
        # Determine number of vehicles
        if mode == OFF_PEAK_MODE:
            num_vehicles = OFF_PEAK_DEFAULT_NUM_DRIVERS
        else:  # peak mode
            num_vehicles = PEAK_VIP_NUM_DRIVERS
        
        # Solve VRP
        print("Solving VRP...")
        vrp_result = solve_vrp(
            locations=locations,
            distance_matrix=distance_matrix,
            num_vehicles=num_vehicles,
            max_stops_per_vehicle=MAX_STOPS_PER_DRIVER,
            max_runtime_seconds=5,  # Allow a bit more time for larger problems
        )
        print("VRP solved.")
        print()
        
        # Print VRP results
        print_vrp_results(scenario_name, mode, in_house_orders, vrp_result, num_vehicles)
    else:
        print("No in-house orders to route.")
        print()


if __name__ == "__main__":
    main()

