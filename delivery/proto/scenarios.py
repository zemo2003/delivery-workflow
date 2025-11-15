"""
Hardcoded test scenarios to demonstrate the workflow.

Each scenario returns a dict with 'mode' and 'orders'.
"""

from typing import List, Dict
from .allocation import Order
from .config import KITCHEN_COORDS, OFF_PEAK_MODE, PEAK_MODE


def small_off_peak_scenario() -> Dict:
    """
    Small off-peak scenario: few orders, all can be handled in-house.
    
    Returns dict with 'mode' and 'orders'.
    """
    # Kitchen is at 36.001111, -78.938889
    # Create orders nearby (within ~5-10 km)
    orders = [
        Order(id=1, name="Client A", lat=36.010000, lon=-78.930000, is_vip=False),
        Order(id=2, name="Client B", lat=36.005000, lon=-78.945000, is_vip=False),
        Order(id=3, name="Client C", lat=36.015000, lon=-78.940000, is_vip=True),
        Order(id=4, name="Client D", lat=36.000000, lon=-78.935000, is_vip=False),
        Order(id=5, name="Client E", lat=36.008000, lon=-78.950000, is_vip=False),
    ]
    
    return {
        "mode": OFF_PEAK_MODE,
        "orders": orders,
    }


def over_capacity_off_peak_scenario() -> Dict:
    """
    Over-capacity off-peak scenario: many orders, some must be outsourced.
    
    With 3 drivers × 18 stops = 54 capacity, we'll create 72 orders
    to show overflow behavior.
    """
    orders = []
    
    # Generate 72 orders around the kitchen
    base_lat = KITCHEN_COORDS["lat"]
    base_lon = KITCHEN_COORDS["lon"]
    
    # Create a grid of orders
    for i in range(72):
        # Spread orders in a ~15km radius
        offset_lat = (i % 9 - 4) * 0.02  # ~2km spacing
        offset_lon = (i // 9 - 4) * 0.02
        
        # Make some VIPs (every 5th order)
        is_vip = (i % 5 == 0)
        
        orders.append(Order(
            id=i + 1,
            name=f"Client {chr(65 + (i % 26))}{i // 26 + 1}",  # A1, B1, ..., Z1, A2, ...
            lat=base_lat + offset_lat,
            lon=base_lon + offset_lon,
            is_vip=is_vip,
        ))
    
    return {
        "mode": OFF_PEAK_MODE,
        "orders": orders,
    }


def peak_with_vips_scenario() -> Dict:
    """
    Peak mode scenario: mix of normal and VIP orders.
    
    Non-VIP orders should all be outsourced.
    VIP orders may be served in-house if peak_vip capacity allows.
    """
    base_lat = KITCHEN_COORDS["lat"]
    base_lon = KITCHEN_COORDS["lon"]
    
    orders = []
    
    # Add 10 non-VIP orders (all will be outsourced)
    for i in range(10):
        offset_lat = (i % 5 - 2) * 0.015
        offset_lon = (i // 5 - 1) * 0.015
        orders.append(Order(
            id=i + 1,
            name=f"Regular Client {i + 1}",
            lat=base_lat + offset_lat,
            lon=base_lon + offset_lon,
            is_vip=False,
        ))
    
    # Add 5 VIP orders (some may be in-house if capacity allows)
    for i in range(5):
        offset_lat = (i % 3 - 1) * 0.012
        offset_lon = (i // 3 - 1) * 0.012
        orders.append(Order(
            id=11 + i,
            name=f"VIP Client {chr(65 + i)}",  # VIP Client A, B, C, D, E
            lat=base_lat + offset_lat,
            lon=base_lon + offset_lon,
            is_vip=True,
        ))
    
    return {
        "mode": PEAK_MODE,
        "orders": orders,
    }

