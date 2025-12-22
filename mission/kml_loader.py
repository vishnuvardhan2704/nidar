"""
KML-based waypoint loader for coverage missions.
Integrates with NIDAR_Path_Planning module.
"""

import sys
import os
from dronekit import LocationGlobalRelative

# Add KML parsing module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'kml_parsing', 'NIDAR_Path_Planning'))

from mover import generate_curved_center_coverage
from lxml import etree


def extract_boundary_from_kml(kml_file):
    """
    Extract boundary polygon from KML file.
    
    Args:
        kml_file: Path to KML file containing AOI polygon
        
    Returns:
        List of (lat, lon) tuples defining the boundary
    """
    tree = etree.parse(kml_file)
    root = tree.getroot()
    
    ns = {"kml": "http://www.opengis.net/kml/2.2"}
    
    coords = root.xpath(
        ".//kml:Polygon/kml:outerBoundaryIs/kml:LinearRing/kml:coordinates",
        namespaces=ns
    )
    
    if not coords:
        raise ValueError("No polygon found in KML file")
    
    coord_text = coords[0].text.strip()
    
    boundary = []
    for line in coord_text.split():
        lon, lat, *_ = map(float, line.split(","))
        boundary.append((lat, lon))
    
    return boundary


def load_waypoints_from_kml(kml_file, altitude_meters=15.24):
    """
    Generate coverage path waypoints from KML AOI file.
    
    Args:
        kml_file: Path to KML file containing the area of interest
        altitude_meters: Flight altitude in meters (above home)
        
    Returns:
        List of LocationGlobalRelative objects for mission upload
    """
    # Extract boundary from KML
    boundary = extract_boundary_from_kml(kml_file)
    
    # Generate coverage path using NIDAR algorithm
    waypoints_raw = generate_curved_center_coverage(boundary, altitude_meters)
    
    # Convert to DroneKit LocationGlobalRelative format
    waypoints = []
    for wp in waypoints_raw:
        lat = wp[0]
        lon = wp[1]
        alt = wp[2] if len(wp) > 2 else altitude_meters
        waypoints.append(LocationGlobalRelative(lat, lon, alt))
    
    return waypoints


def get_kml_mission_summary(waypoints):
    """
    Get summary of KML-generated mission.
    
    Args:
        waypoints: List of LocationGlobalRelative objects
        
    Returns:
        Human-readable summary string
    """
    if not waypoints:
        return "Mission: No waypoints loaded"
    
    avg_alt = sum(wp.alt for wp in waypoints) / len(waypoints)
    return f"Mission: {len(waypoints)} waypoints (coverage path) at ~{avg_alt:.1f}m altitude"
