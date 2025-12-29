#!/usr/bin/env python3
"""
Autonomous Drone Mission Control System
ArduPilot + DroneKit Implementation

This is the main entry point for waypoint-based autonomous navigation.
"""

import time
import argparse
import threading
from dronekit import VehicleMode

from utils.connection import VehicleConnection
from utils.logger import MissionLogger
from safety.preflight import PreflightChecks
from safety.abort import SafetyAbort
from mission.waypoint_mission import WaypointMission
from mission.mission_data import MissionData
from pymavlink import mavutil
from utils.geotagging import GeotaggingService
from utils.person_sim import PersonSimulator


class MissionController:
    """Main mission control orchestrator."""
    
    def __init__(self, connection_string):
        """
        Initialize mission controller.
        
        Args:
            connection_string: MAVLink connection string
        """
        self.connection_string = connection_string
        self.vehicle = None
        self.preflight = None
        self.safety = None
        self.mission = None
        
        # Abort flag and lock for thread-safe abort handling
        self.abort_flag = False
        self.abort_lock = threading.Lock()
        self.abort_mode = 'rtl'  # Default abort mode
        self.geotag_service = GeotaggingService()
        self.person_sim = None # Will be initialized after KML loading
        self.telemetry_thread = None
    
    def connect(self):
        """Establish connection to vehicle."""
        self.vehicle = VehicleConnection.connect_vehicle(self.connection_string)
        if not self.vehicle:
            return False
        
        # Initialize subsystems
        self.preflight = PreflightChecks(self.vehicle)
        self.safety = SafetyAbort(self.vehicle)
        self.mission = WaypointMission(self.vehicle)
        
        # Senior Dev Parameter Overrides for Mission Success
        try:
            MissionLogger.info("Applying production-grade flight overrides...")
            self.vehicle.parameters['ARSPD_USE'] = 0         # Disable buggy SITL airspeed
            self.vehicle.parameters['WP_RADIUS'] = 20.0      # Optimal for 18m/s cruise
            self.vehicle.parameters['WP_LOITER_RAD'] = 50.0 
            self.vehicle.parameters['Q_ASSIST_SPEED'] = 12.0 # Passive stall safety
            MissionLogger.success("Parameters set: ARSPD=OFF, WP_RADIUS=20m")
        except Exception as e:
            MissionLogger.warning(f"Parameter override failed: {e}")
        
        # Start background telemetry logging
        self.telemetry_thread = threading.Thread(target=self._telemetry_logging_loop, daemon=True)
        self.telemetry_thread.start()
        
        return True

    def _telemetry_logging_loop(self):
        """Background loop for telemetry logging and ML Person Detection Simulation."""
        MissionLogger.info("Starting 5-second telemetry and detection service...")
        while self.vehicle:
            try:
                # Get fresh location
                loc = self.vehicle.location.global_relative_frame
                if not loc or loc.lat is None:
                    time.sleep(1)
                    continue

                # 1. Log Telemetry
                try:
                    self.geotag_service.log_telemetry(loc.lat, loc.lon, loc.alt)
                except Exception as e:
                    # If JSON is corrupted, reset it
                    MissionLogger.error(f"Log error: {e}. Resetting logs...")
                    with open(self.geotag_service.telemetry_file, 'w') as f: f.write('[]')

                # 2. Simulate ML Person Detection
                if self.person_sim:
                    detected_people = self.person_sim.check_detection(loc.lat, loc.lon, loc.alt)
                    for person in detected_people:
                        # 3. Geotag with redundancy protection
                        if self.geotag_service.add_geotag(person['lat'], person['lon'], label="person"):
                            MissionLogger.success(f"🔥 [DETECTION] Person detected at {person['lat']:.6f}, {person['lon']:.6f}. Geotagged!")
            except Exception as e:
                pass
            time.sleep(5)
    
    def arm_and_takeoff(self, altitude):
        MissionLogger.header("ARMING AND TAKEOFF")

        # 1. GUIDED mode
        MissionLogger.info("Setting GUIDED mode...")
        self.vehicle.mode = VehicleMode("GUIDED")
        while self.vehicle.mode.name != "GUIDED":
            time.sleep(1)
        MissionLogger.success("GUIDED mode set")

        # 2. Arm
        MissionLogger.info("Arming motors...")
        self.vehicle.armed = True
        while not self.vehicle.armed:
            time.sleep(1)
        MissionLogger.success("Vehicle armed")

        # 3. VTOL TAKEOFF (CORRECT for QuadPlane)
        MissionLogger.state(f"VTOL taking off to {altitude}m")
        self.vehicle.simple_takeoff(altitude)

        # 4. Wait for climb
        while True:
            alt = self.vehicle.location.global_relative_frame.alt
            MissionLogger.info(f"Altitude: {alt:.1f}m / {altitude}m")

            if alt >= altitude * 0.9:
                MissionLogger.success("Takeoff successful")
                return True

            time.sleep(1)

    
    def execute_mission(self):
        """Execute the complete autonomous mission sequence with abort capability."""
        
        try:
            # Step 1: Pre-flight checks
            if not self.preflight.run_all_checks():
                MissionLogger.error("Pre-flight checks failed - aborting mission")
                return False
            
            # Check abort before starting
            with self.abort_lock:
                if self.abort_flag:
                    MissionLogger.warning("Mission aborted before start")
                    return False
            
            # Step 2: Upload mission
            MissionLogger.header("MISSION UPLOAD")
            waypoints = MissionData.get_waypoints()
            MissionLogger.info(MissionData.get_mission_summary())
            
            if not self.mission.upload_mission(waypoints):
                MissionLogger.error("Mission upload failed - aborting")
                return False
            
            # Initialize Person Simulator using mission boundary
            self.person_sim = PersonSimulator(MissionData.BOUNDARY_GPS, num_people=8)
            
            # Step 3: Auto-start countdown (no manual confirmation)
            MissionLogger.header("AUTO-START SEQUENCE")
            MissionLogger.info("Mission ready - starting in 3 seconds...")
            MissionLogger.info(f"Takeoff altitude: {MissionData.TAKEOFF_ALTITUDE}m")
            MissionLogger.info(f"Waypoints: {len(waypoints)} (5-second hover at each)")
            
            for i in range(3, 0, -1):
                with self.abort_lock:
                    if self.abort_flag:
                        MissionLogger.warning("Mission aborted during countdown")
                        return False
                MissionLogger.info(f"Starting in {i}...")
                time.sleep(1)
            
            # Check abort before arming
            with self.abort_lock:
                if self.abort_flag:
                    MissionLogger.warning("Mission aborted before arm")
                    return False
            
            # Step 4: Arm and takeoff in GUIDED mode
            if not self.arm_and_takeoff(MissionData.TAKEOFF_ALTITUDE):
                MissionLogger.error("Takeoff failed - aborting")
                return False
            
            # Check abort after takeoff
            with self.abort_lock:
                if self.abort_flag:
                    if self.abort_mode == 'land':
                        MissionLogger.warning("Mission aborted - initiating emergency landing")
                        self.safety.emergency_land()
                    else:
                        MissionLogger.warning("Mission aborted - initiating RTL")
                        self.safety.return_to_launch()
                    return False
            
            # Step 5: Switch to AUTO mode for waypoint navigation
            MissionLogger.header("AUTONOMOUS NAVIGATION")
            if not self.mission.start_mission():
                MissionLogger.error("Failed to start AUTO mode - initiating RTL")
                self.safety.return_to_launch()
                return False
            
            # Step 6: Monitor mission progress with abort checking and battery monitoring
            last_waypoint = 0
            while True:
                # Check abort flag
                with self.abort_lock:
                    if self.abort_flag:
                        if self.abort_mode == 'land':
                            MissionLogger.warning("Mission aborted during flight - initiating emergency landing")
                            self.safety.emergency_land()
                            # Wait for landing to complete
                            while not self.safety.monitor_landing():
                                time.sleep(2)
                            return False
                        elif self.abort_mode in ['rtl', 'quit']:
                            MissionLogger.warning("Mission aborted during flight - initiating RTL")
                            self.safety.return_to_launch()
                            # Wait for RTL and landing to complete
                            while not self.safety.monitor_landing():
                                time.sleep(2)
                            return False
                        else:
                            MissionLogger.warning("Mission aborted during flight - initiating RTL")
                            self.safety.return_to_launch()
                            # Wait for RTL and landing to complete
                            while not self.safety.monitor_landing():
                                time.sleep(2)
                            return False
                
                # Check battery level for failsafe
                battery = self.vehicle.battery
                if battery and battery.level is not None:
                    battery_percent = battery.level
                    
                    # Critical battery - immediate RTL
                    if battery_percent <= 15:
                        MissionLogger.error(f"CRITICAL BATTERY: {battery_percent}% - Initiating immediate RTL")
                        self.safety.return_to_launch()
                        # Wait for RTL and landing to complete
                        while not self.safety.monitor_landing():
                            time.sleep(2)
                        return False
                    
                    # Low battery warning
                    elif battery_percent <= 25:
                        MissionLogger.warning(f"LOW BATTERY WARNING: {battery_percent}%")
                
                status = self.mission.get_mission_status()
                current_wp = status['current_waypoint']
                
                # Log waypoint transitions
                if current_wp != last_waypoint:
                    MissionLogger.state(
                        f"Waypoint {current_wp}/{status['total_waypoints']} | "
                        f"Alt: {status['altitude']:.1f}m | "
                        f"Speed: {status['groundspeed']:.1f}m/s | "
                        f"Battery: {battery.level if battery and battery.level else 'N/A'}%"
                    )
                    last_waypoint = current_wp
                
                # Check if mission complete
                if self.mission.monitor_mission():
                    break
                
                time.sleep(1)
            
            # Step 7: Mission Complete - Programmatic VTOL Land
            MissionLogger.header("MISSION COMPLETE - INITIATING AUTOMATED LANDING")
            
            # Switch to GUIDED for precise control
            self.vehicle.mode = VehicleMode("GUIDED")
            while self.vehicle.mode.name != "GUIDED":
                time.sleep(1)
            
            # 1. Slow down
            self.vehicle.groundspeed = 7.0 
            
            # 2. Return to home position
            home = self.vehicle.home_location
            MissionLogger.info("Returning to home base...")
            self.vehicle.simple_goto(home)
            
            # 3. Monitor arrival
            while True:
                curr = self.vehicle.location.global_relative_frame
                dist = self.mission._get_distance_meters(curr.lat, curr.lon, home.lat, home.lon)
                if dist < 10: # Within 10m of home
                    break
                time.sleep(1)
            
            # 4. Direct VTOL land
            MissionLogger.state("Executing final VTOL Landing")
            self.vehicle.mode = VehicleMode("LAND")
            
            # Step 8: Monitor landing
            while not self.safety.monitor_landing():
                time.sleep(2)
            
            MissionLogger.success("Mission completed successfully!")
            return True
            
        except KeyboardInterrupt:
            MissionLogger.warning("\nMission interrupted by user - initiating emergency landing")
            self.safety.emergency_land()
            
            # Wait for landing
            while not self.safety.monitor_landing():
                time.sleep(2)
            
            return False
        
        except Exception as e:
            MissionLogger.error(f"Mission error: {str(e)}")
            MissionLogger.warning("Initiating emergency landing")
            self.safety.emergency_land()
            return False
    
    def shutdown(self):
        """Clean shutdown sequence."""
        MissionLogger.header("SHUTDOWN")
        
        if self.vehicle:
            # Ensure vehicle is disarmed
            if self.vehicle.armed:
                MissionLogger.warning("Vehicle still armed - disarming...")
                self.safety.force_disarm()
            
            # Close connection
            VehicleConnection.close_vehicle(self.vehicle)
        
        MissionLogger.success("Shutdown complete")


def abort_listener(controller):
    """Listen for abort command in separate thread with enhanced interface."""
    print("\n" + "="*60)
    print("🚁 MISSION CONTROL INTERFACE")
    print("="*60)
    print("Commands:")
    print("  'abort'     - Return to launch (RTL)")
    print("  'land'      - Emergency land at current location")
    print("  'status'    - Show current mission status")
    print("  'quit'      - Exit mission control")
    print("="*60)
    print("Type your command:")
    
    while not controller.abort_flag:
        try:
            user_input = input().strip().lower()
            
            if user_input == 'abort':
                with controller.abort_lock:
                    controller.abort_flag = True
                    controller.abort_mode = 'rtl'  # Return to launch
                MissionLogger.warning("⚠️  ABORT COMMAND RECEIVED - INITIATING RTL!")
                break
                
            elif user_input == 'land':
                with controller.abort_lock:
                    controller.abort_flag = True
                    controller.abort_mode = 'land'  # Emergency land
                MissionLogger.warning("⚠️  EMERGENCY LAND COMMAND RECEIVED!")
                break
                
            elif user_input == 'status':
                if controller.vehicle:
                    battery = controller.vehicle.battery
                    location = controller.vehicle.location.global_relative_frame
                    mode = controller.vehicle.mode.name
                    
                    print(f"\n📊 MISSION STATUS:")
                    print(f"   Mode: {mode}")
                    print(f"   Altitude: {location.alt:.1f}m" if location else "   Altitude: N/A")
                    print(f"   Battery: {battery.level}% ({battery.voltage}V)" if battery and battery.level else "   Battery: N/A")
                    print(f"   Armed: {controller.vehicle.armed}")
                    print("   Type 'status' again for updated info\n")
                else:
                    print("❌ No vehicle connected")
                    
            elif user_input == 'quit':
                MissionLogger.warning("User requested mission exit")
                with controller.abort_lock:
                    controller.abort_flag = True
                    controller.abort_mode = 'quit'
                break
                
            elif user_input:
                print(f"Unknown command: '{user_input}'. Type 'abort', 'land', 'status', or 'quit'")
                
        except KeyboardInterrupt:
            print("\nKeyboard interrupt - use 'abort', 'land', or 'quit' commands")
        except:
            break


def main():
    """Main entry point."""
    
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description='Autonomous Drone Mission Control')
    parser.add_argument(
        '--connect',
        default='udp:127.0.0.1:14551',
        help='Vehicle connection string (default: udp:127.0.0.1:14551 for SITL)'
    )
    args = parser.parse_args()
    
    # Display banner
    MissionLogger.header("AUTONOMOUS DRONE NAVIGATION SYSTEM")
    MissionLogger.info("ArduPilot + DroneKit Mission Control")
    MissionLogger.info(f"Connection: {args.connect}")
    MissionLogger.info("Type 'abort' at any time to stop the mission")
    
    # Create controller
    controller = MissionController(args.connect)
    
    try:
        # Connect to vehicle
        if not controller.connect():
            MissionLogger.error("Failed to connect to vehicle")
            return
        
        # Start abort listener thread
        abort_thread = threading.Thread(target=abort_listener, args=(controller,), daemon=True)
        abort_thread.start()
        
        # Execute mission (will auto-start after pre-flight)
        controller.execute_mission()
        
    finally:
        # Always shutdown cleanly
        controller.shutdown()


if __name__ == "__main__":
    main()
