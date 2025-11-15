"""
Business logic for allocating orders to in-house vs outsourced.

Handles off-peak vs peak modes, VIP vs non-VIP rules.
"""

from dataclasses import dataclass
from typing import List, Dict, Tuple


@dataclass
class Order:
    """Represents a delivery order."""
    id: int
    name: str
    lat: float
    lon: float
    is_vip: bool = False


def split_orders_by_mode(
    orders: List[Order],
    mode: str,
    off_peak_num_drivers: int,
    peak_num_drivers: int,
    peak_vip_num_drivers: int,
    max_stops_per_driver: int,
) -> Tuple[List[Order], List[Order], Dict[str, int]]:
    """
    Split orders into in-house vs outsourced based on operating mode and capacity.
    
    Args:
        orders: List of orders to allocate.
        mode: "off_peak" or "peak"
        off_peak_num_drivers: Number of drivers available in off-peak mode.
        peak_num_drivers: Number of drivers available in peak mode (usually 0).
        peak_vip_num_drivers: Number of drivers available for VIPs in peak mode.
        max_stops_per_driver: Maximum stops per driver.
    
    Returns:
        Tuple of (in_house_orders, outsourced_orders, stats_dict)
    """
    stats = {
        "num_in_house": 0,
        "num_outsourced": 0,
        "num_vip_in_house": 0,
        "num_vip_outsourced": 0,
        "num_non_vip_in_house": 0,
        "num_non_vip_outsourced": 0,
    }
    
    if mode == "off_peak":
        # Off-peak: all orders are eligible for in-house
        # Limited only by capacity
        available_drivers = off_peak_num_drivers
        max_in_house_stops = available_drivers * max_stops_per_driver
        
        # Sort orders: VIPs first, then by ID
        sorted_orders = sorted(orders, key=lambda o: (not o.is_vip, o.id))
        
        # Assign up to capacity
        in_house_orders = sorted_orders[:max_in_house_stops]
        outsourced_orders = sorted_orders[max_in_house_stops:]
        
        # Update stats
        stats["num_in_house"] = len(in_house_orders)
        stats["num_outsourced"] = len(outsourced_orders)
        
        for order in in_house_orders:
            if order.is_vip:
                stats["num_vip_in_house"] += 1
            else:
                stats["num_non_vip_in_house"] += 1
        
        for order in outsourced_orders:
            if order.is_vip:
                stats["num_vip_outsourced"] += 1
            else:
                stats["num_non_vip_outsourced"] += 1
        
    elif mode == "peak":
        # Peak: default capacity is zero
        # Non-VIP orders -> always outsourced
        # VIP orders -> may be allocated in-house if capacity allows
        
        non_vip_orders = [o for o in orders if not o.is_vip]
        vip_orders = [o for o in orders if o.is_vip]
        
        # All non-VIP orders go to outsourced
        outsourced_orders = non_vip_orders.copy()
        stats["num_non_vip_outsourced"] = len(non_vip_orders)
        
        # For VIPs: check if we have capacity
        available_vip_drivers = peak_vip_num_drivers
        max_vip_in_house_stops = available_vip_drivers * max_stops_per_driver
        
        # Sort VIPs by ID for consistent allocation
        sorted_vips = sorted(vip_orders, key=lambda o: o.id)
        
        # Assign VIPs up to capacity
        vip_in_house = sorted_vips[:max_vip_in_house_stops]
        vip_outsourced = sorted_vips[max_vip_in_house_stops:]
        
        in_house_orders = vip_in_house.copy()
        outsourced_orders.extend(vip_outsourced)
        
        # Update stats
        stats["num_in_house"] = len(in_house_orders)
        stats["num_outsourced"] = len(outsourced_orders)
        stats["num_vip_in_house"] = len(vip_in_house)
        stats["num_vip_outsourced"] = len(vip_outsourced)
        stats["num_non_vip_in_house"] = 0  # Always zero in peak mode
        
    else:
        raise ValueError(f"Unknown mode: {mode}")
    
    return in_house_orders, outsourced_orders, stats

