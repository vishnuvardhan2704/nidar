"""
Example: Generate waypoints from KML file
Demonstrates how to use the KML loader module independently
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mission.kml_loader import load_waypoints_from_kml

# Configuration
KML_FILE = "examples/example_survey_area.kml"
ALTITUDE = 15.24  # meters (50 feet)

# Load waypoints from KML
waypoints = load_waypoints_from_kml(KML_FILE, ALTITUDE)

# Display results
print(f"\n✅ Generated {len(waypoints)} waypoints from KML")
print(f"\nFirst 5 waypoints:")
for i, wp in enumerate(waypoints[:5]):
    print(f"  WP{i+1}: ({wp.lat:.6f}, {wp.lon:.6f}, {wp.alt:.2f}m)")

print(f"\nLast waypoint:")
wp = waypoints[-1]
print(f"  WP{len(waypoints)}: ({wp.lat:.6f}, {wp.lon:.6f}, {wp.alt:.2f}m)")

print(f"\nTotal coverage path length: {len(waypoints)} waypoints")
print(f"Flight altitude: {ALTITUDE}m")
