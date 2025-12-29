"""
Mission waypoint definitions.
Define your autonomous flight path here.
"""

import os
from dronekit import LocationGlobalRelative


class MissionData:
    """Defines waypoint mission for autonomous flight."""
    
    # Takeoff altitude (meters above home) - 40m to clear all obstacles (trees)
    TAKEOFF_ALTITUDE = 40.0
    
    # Default airspeed (m/s)
    DEFAULT_AIRSPEED = 5.0
    
    # Mission source: 'static' or 'kml'
    MISSION_SOURCE = os.getenv('MISSION_SOURCE', 'static')
    
    # KML file path (for KML missions)
    KML_FILE = os.getenv('KML_FILE', 'missions/new_area.kml')
    
    # KML mission altitude (meters)
    KML_ALTITUDE = float(os.getenv('KML_ALTITUDE', '15.24'))

    # Boundary coordinates (populated during KML loading)
    BOUNDARY_GPS = None
    
    @staticmethod
    def get_waypoints():
        """
        Returns list of mission waypoints.
        
        Mission source can be controlled via environment variable:
          export MISSION_SOURCE=kml
          export KML_FILE=missions/my_area.kml
          export KML_ALTITUDE=20.0
          
        Or keep default MISSION_SOURCE=static for hardcoded waypoints.
        
        Each waypoint is a LocationGlobalRelative object:
        - latitude (degrees)
        - longitude (degrees)
        - altitude (meters above home)
        
        NOTE: These coordinates are for SITL simulation.
        For real flights, replace with actual GPS coordinates.
        
        HOW TO SET WAYPOINTS:
        1. Get GPS coordinates from Google Maps, QGC, or mission planner
        2. Format: LocationGlobalRelative(latitude, longitude, altitude)
        3. Altitude is in METERS ABOVE HOME (not above sea level)
        4. ~0.0001° latitude/longitude ≈ 11 meters
        5. ~0.00027° latitude/longitude ≈ 30 meters (100 feet)
        
        Current pattern: Hexagon with 6 waypoints, ~30m apart, 10m altitude
        """
        
        if MissionData.MISSION_SOURCE == 'kml':
            # Load waypoints from KML file
            from mission.kml_loader import load_waypoints_from_kml, extract_boundary_from_kml
            
            if not os.path.exists(MissionData.KML_FILE):
                raise FileNotFoundError(f"KML file not found: {MissionData.KML_FILE}")
            
            # Cache the boundary for simulation purposes (ML Person Detection)
            MissionData.BOUNDARY_GPS = extract_boundary_from_kml(MissionData.KML_FILE)
            
            return load_waypoints_from_kml(MissionData.KML_FILE, MissionData.KML_ALTITUDE)
        
        # Static waypoints (default)
        waypoints = [
            # Waypoint 1: North - Starting point
            LocationGlobalRelative(-35.3632607, 149.1652351, 10.0),
            
            # Waypoint 2: Northeast - ~30m at 60° angle
            LocationGlobalRelative(-35.3633757, 149.1654851, 10.0),
            
            # Waypoint 3: Southeast - ~30m south from WP2
            LocationGlobalRelative(-35.3636257, 149.1654851, 10.0),
            
            # Waypoint 4: South - ~30m south from WP3
            LocationGlobalRelative(-35.3637407, 149.1652351, 10.0),
            
            # Waypoint 5: Southwest - ~30m west from WP4
            LocationGlobalRelative(-35.3636257, 149.1649851, 10.0),
            
            # Waypoint 6: Northwest - ~30m north from WP5 (completes hexagon)
            LocationGlobalRelative(-35.3633757, 149.1649851, 10.0),
        ]
        
        return waypoints
    
    @staticmethod
    def get_mission_summary():
        """Returns human-readable mission summary."""
        waypoints = MissionData.get_waypoints()
        
        if MissionData.MISSION_SOURCE == 'kml':
            from mission.kml_loader import get_kml_mission_summary
            return get_kml_mission_summary(waypoints)
        
        return f"Mission: {len(waypoints)} waypoints at {MissionData.TAKEOFF_ALTITUDE}m altitude"

