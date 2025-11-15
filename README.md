# In-House Logistics Optimizer POC

Proof-of-concept logistics optimizer using PyVRP + OSRM, modeling off-peak vs peak operating modes, dual-use employees, and VIP overrides.

## Purpose

This POC demonstrates a mathematical model for allocating delivery orders between in-house drivers and 3rd-party couriers based on:

- **Off-peak mode**: Dual-use staff (cleaning staff) can run deliveries with finite capacity (num_drivers × max_stops_per_driver)
- **Peak mode**: Default in-house capacity is zero, except for VIP edge cases with limited capacity
- **Routing**: In-house orders are optimized using PyVRP with OSRM distance matrices

**Note**: This is a proof-of-concept only. No 3rd-party courier APIs are called; orders are simply labeled as "in-house" vs "outsourced".

## Setup

1. Create a virtual environment:
```bash
python -m venv .venv
```

2. Activate the virtual environment:
```bash
# On Windows:
.venv\Scripts\activate

# On macOS/Linux:
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run scenarios to see the allocation and routing behavior:

```bash
# Small off-peak scenario (all orders fit in-house)
python -m delivery.proto.run_scenario small_off_peak

# Over-capacity off-peak scenario (some orders outsourced)
python -m delivery.proto.run_scenario over_capacity

# Peak mode scenario (non-VIP outsourced, VIP may be in-house)
python -m delivery.proto.run_scenario peak_with_vips
```

## How It Works

### Off-Peak Mode

- All orders are eligible for in-house delivery
- Capacity is limited by: `num_drivers × max_stops_per_driver` (default: 3 × 18 = 54 stops)
- Orders are prioritized: VIPs first, then by ID
- Orders beyond capacity are marked as "outsourced"
- In-house orders are routed using PyVRP optimization

### Peak Mode

- Default in-house capacity is **zero**
- All non-VIP orders are automatically outsourced
- VIP orders may be allocated in-house if `peak_vip_num_drivers > 0` (default: 1 driver)
- VIP capacity is limited by: `peak_vip_num_drivers × max_stops_per_driver` (default: 1 × 18 = 18 stops)
- Remaining VIP orders beyond capacity are outsourced

### Distance Matrix

- Uses OSRM `/table` API for real road distances
- Falls back to Haversine (straight-line) distance if OSRM is unavailable
- **Note**: The public OSRM endpoint (`http://router.project-osrm.org`) is for POC only and may have rate limits

### Output

Each scenario prints:
1. **Allocation Summary**: Which orders are in-house vs outsourced, with VIP breakdown
2. **VRP Routes**: Optimized routes for in-house orders showing:
   - Route sequence (Kitchen → Client → ... → Kitchen)
   - Total distance per route
   - Total distance across all routes
   - Unserved clients (if any)

## Project Structure

```
delivery/
  proto/
    __init__.py
    config.py              # Configuration (kitchen coords, capacity rules)
    osrm_client.py         # OSRM distance matrix builder
    vrp_model.py           # PyVRP solver wrapper
    allocation.py          # Business logic (off-peak/peak splitting)
    scenarios.py           # Hardcoded test scenarios
    run_scenario.py        # CLI entry point
  README.md
  requirements.txt
```

## Configuration

Edit `delivery/proto/config.py` to adjust:
- Kitchen coordinates
- OSRM base URL (or set `OSRM_BASE_URL` environment variable)
- Driver capacity settings:
  - `OFF_PEAK_DEFAULT_NUM_DRIVERS` (default: 3)
  - `MAX_STOPS_PER_DRIVER` (default: 18)
  - `PEAK_DEFAULT_NUM_DRIVERS` (default: 0)
  - `PEAK_VIP_NUM_DRIVERS` (default: 1)

## Example Output

```
======================================================================
SCENARIO: peak_with_vips
======================================================================
Mode: peak
Total orders: 15
VIP orders: 5
Non-VIP orders: 10

======================================================================
ALLOCATION SUMMARY
======================================================================
Total orders: 15

In-house orders: 3
  - VIP: 3
  - Non-VIP: 0

Outsourced orders: 12
  - VIP: 2
  - Non-VIP: 10

Example in-house orders:
  - VIP Client A (ID: 11) [VIP]
  - VIP Client B (ID: 12) [VIP]
  - VIP Client C (ID: 13) [VIP]
  ... and 0 more

======================================================================
VRP RESULT (scenario: peak_with_vips)
======================================================================
Mode: peak
Drivers available: 1
Max stops/driver: 18

In-house Routes:

  Route 1 – total 12.45 km:
    Kitchen -> VIP Client A -> VIP Client C -> VIP Client B -> Kitchen

Total in-house distance: 12.45 km
```

