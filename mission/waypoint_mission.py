"""
Waypoint mission upload and execution using ArduPilot AUTO mode.
"""

from dronekit import VehicleMode, Command
from pymavlink import mavutil
import time
import math
from utils.logger import MissionLogger


class WaypointMission:
    """Handles mission upload and AUTO mode execution."""
    
    def __init__(self, vehicle):
        """
        Initialize mission handler.
        
        Args:
            vehicle: DroneKit Vehicle object
        """
        self.vehicle = vehicle

    def _calculate_heading(self, lat1, lon1, lat2, lon2):
        """Calculate heading between two points in degrees."""
        d_lon = math.radians(lon2 - lon1)
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        
        y = math.sin(d_lon) * math.cos(lat2_rad)
        x = math.cos(lat1_rad) * math.sin(lat2_rad) - math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(d_lon)
        
        heading = math.atan2(y, x)
        return (math.degrees(heading) + 360) % 360

    def _get_distance_meters(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two GPS points in meters."""
        R = 6371000 
        d_lat = math.radians(lat2 - lat1)
        d_lon = math.radians(lon2 - lon1)
        a = (math.sin(d_lat/2)**2 + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(d_lon/2)**2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c

    def upload_mission(self, waypoints):
        """
        Senior Dev Implementation:
        Robust mission with transition enforcement to stop 'infinite circling'.
        """
        cmds = self.vehicle.commands
        cmds.clear()
        
        # 1. Initial State: Forward Transition (Ensures we don't 'hover' mission)
        cmds.add(Command(0, 0, 0, mavutil.mavlink.MAV_FRAME_MISSION,
                         mavutil.mavlink.MAV_CMD_DO_VTOL_TRANSITION, 0, 0,
                         4, 0, 0, 0, 0, 0, 0)) # 4 = Fixed Wing Force
        
        # 2. Set Cruise Speed
        cmds.add(Command(0, 0, 0, mavutil.mavlink.MAV_FRAME_MISSION,
                         mavutil.mavlink.MAV_CMD_DO_CHANGE_SPEED, 0, 0,
                         1, 18.0, -1, 0, 0, 0, 0)) # 18m/s Groundspeed

        for i, waypoint in enumerate(waypoints):
            # Pure NAV_WAYPOINT - no speed shifts
            cmds.add(Command(
                0, 0, 0,
                mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT,
                mavutil.mavlink.MAV_CMD_NAV_WAYPOINT,
                0, 0,
                0, 0, 0, 0,
                waypoint.lat,
                waypoint.lon,
                waypoint.alt
            ))
            
        try:
            cmds.upload()
            MissionLogger.success(f"Raw Mission ({len(waypoints)} pts) uploaded.")
            return True
        except Exception as e:
            MissionLogger.error(f"Upload failed: {e}")
            return False
        
        try:
            cmds.upload()
            MissionLogger.success("Scouting mission with Forced VTOL LAND uploaded.")
            return True
        except Exception as e:
            MissionLogger.error(f"Mission upload failed: {str(e)}")
            return False

    def start_mission(self):
        """Switch to AUTO mode to begin waypoint navigation."""
        MissionLogger.state("Starting AUTO mode mission execution")
        try:
            self.vehicle.mode = VehicleMode("AUTO")
            timeout = 5
            start_time = time.time()
            while self.vehicle.mode.name != "AUTO":
                if time.time() - start_time > timeout:
                    MissionLogger.error("Failed to enter AUTO mode")
                    return False
                time.sleep(0.1)
            return True
        except Exception as e:
            MissionLogger.error(f"Failed to start mission: {str(e)}")
            return False
    
    def monitor_mission(self):
        """Monitor mission progress."""
        if self.vehicle.mode.name != "AUTO":
            return True
        current_wp = self.vehicle.commands.next
        total_wp = self.vehicle.commands.count
        if current_wp >= total_wp:
            MissionLogger.success("Scouting complete. Landing...")
            return True
        return False
    
    def get_mission_status(self):
        """Get current mission status."""
        return {
            'mode': self.vehicle.mode.name,
            'current_waypoint': self.vehicle.commands.next,
            'total_waypoints': self.vehicle.commands.count,
            'armed': self.vehicle.armed,
            'altitude': self.vehicle.location.global_relative_frame.alt,
            'groundspeed': self.vehicle.groundspeed,
        }
