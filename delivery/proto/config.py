"""
Configuration module for the logistics optimizer POC.

Hardcodes kitchen location, OSRM settings, and capacity rules
for off-peak vs peak operating modes.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Kitchen (depot) coordinates
KITCHEN_COORDS = {
    "name": "Main Kitchen",
    "lat": 36.001111,
    "lon": -78.938889,
}

# OSRM configuration
# Public demo endpoint for POC only - not for production use
OSRM_BASE_URL = os.getenv(
    "OSRM_BASE_URL",
    "http://router.project-osrm.org"  # public demo: POC only
)

# Capacity configuration for dual-use staff
# Off-peak: dual-use staff can run deliveries
OFF_PEAK_DEFAULT_NUM_DRIVERS = 3
MAX_STOPS_PER_DRIVER = 18

# Peak: by default, no in-house capacity.
# Optionally, we can allow 1 driver for VIP edge cases.
PEAK_DEFAULT_NUM_DRIVERS = 0          # base assumption: all third-party
PEAK_VIP_NUM_DRIVERS = 1             # optional override capacity for VIPs

# Operating mode constants
OFF_PEAK_MODE = "off_peak"
PEAK_MODE = "peak"

