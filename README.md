# ArduPilot VTOL Autonomous Survey Drone System

**Production-Grade Autonomous Navigation with KML-Based Coverage Path Planning**

This project implements a complete autonomous survey drone system using ArduPilot SITL, DroneKit, and intelligent coverage path planning. The system replaces traditional PX4 + ROS2 offboard control with ArduPilot's robust mission-based AUTO mode, eliminating the complexity of setpoint streaming while maintaining precise waypoint navigation.

**🚁 VTOL Ready:** Designed for ArduPlane QuadPlane firmware on Pixhawk 2.4.8 hardware.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Quick Start](#quick-start)
- [System Architecture](#system-architecture)
- [How It Works](#how-it-works)
- [ArduPilot vs PX4: Key Differences](#ardupilot-vs-px4-key-differences)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Running the System](#running-the-system)
- [Mission Control Interface](#mission-control-interface)
- [Mission Configuration](#mission-configuration)
- [Safety Features](#safety-features)
- [Real Hardware Deployment](#real-hardware-deployment)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

### Purpose

This system enables autonomous survey missions for aerial coverage of defined areas using VTOL (Vertical Takeoff and Landing) drones. Key capabilities:

- **KML-Based Mission Planning**: Define survey areas using Google Earth KML files
- **Intelligent Coverage Paths**: Automatic lawn-mower pattern generation with optimized turns
- **VTOL Operations**: QuadPlane firmware support for vertical takeoff/landing and fixed-wing cruise
- **Mission-Based Control**: ArduPilot AUTO mode (no setpoint streaming required)
- **Production Ready**: Designed for Pixhawk 2.4.8 hardware with ArduPlane QuadPlane firmware
- **Safety First**: Pre-flight checks, abort capabilities, RTL failsafe, battery monitoring

### Target Applications

- Agricultural field surveys
- Infrastructure inspection
- Search and rescue operations
- Environmental monitoring
- Photogrammetry and mapping
- Disaster response and damage assessment

### Vehicle Type: VTOL QuadPlane

- **Firmware**: ArduPlane (QuadPlane mode)
- **Hardware**: Pixhawk 2.4.8 with VTOL airframe
- **Takeoff**: Vertical (multirotor mode)
- **Cruise**: Fixed-wing (efficient forward flight)
- **Landing**: Vertical (multirotor mode)
- **Transition**: Automatic between modes

---

## ✨ Key Features

### Mission Planning
- ✅ KML polygon import from Google Earth
- ✅ Automatic lawn-mower coverage path generation
- ✅ Curved turns for smooth flight transitions
- ✅ Altitude and overlap optimization
- ✅ Ordered waypoint preservation

### VTOL Operations
- ✅ Vertical takeoff in QGUIDED mode
- ✅ Automatic transition to fixed-wing cruise
- ✅ AUTO mode waypoint navigation
- ✅ RTL with automatic VTOL landing
- ✅ Emergency LAND at current position

### Safety & Reliability
- ✅ Pre-flight GPS and battery checks
- ✅ SITL-aware battery validation
- ✅ Real-time mission monitoring
- ✅ Interactive abort interface (`abort`, `land`, `status`)
- ✅ Automatic RTL on low battery (≤15%)
- ✅ Battery warnings (≤25%)
- ✅ Proper landing confirmation

### Development & Testing
- ✅ ArduPilot SITL simulation
- ✅ MAVProxy for ground station connectivity
- ✅ QGroundControl integration
- ✅ Automated mission launcher scripts
- ✅ Real-time SITL console viewing
- ✅ Comprehensive logging and debugging

---

## 🚀 Quick Start

### Prerequisites
```bash
# Ubuntu 24.04 / 22.04 / 20.04
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git
```

### 1. Clone and Setup Project
```bash
git clone <your-repo-url> ardupilot_anav
cd ardupilot_anav

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install ArduPilot SITL
```bash
cd ~
git clone https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git submodule update --init --recursive
Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile

# Build ArduPlane for VTOL (QuadPlane)
./waf configure --board=sitl
./waf build --target=bin/arduplane
```

### 3. Run Mission (Automated)
```bash
cd ~/ardupilot_anav
./run_mission.sh
```

**The script will:**
1. ✅ List available KML files
2. 📁 Prompt for KML file selection
3. 📐 Prompt for flight altitude
4. 🎯 Generate coverage waypoints
5. 🚁 Start ArduPlane SITL (QuadPlane)
6. 📡 Execute autonomous VTOL mission

### 4. Mission Control Interface

During flight, use these commands:
```
🚁 MISSION CONTROL INTERFACE
============================================================
Commands:
  'abort'     - Return to launch (RTL)
  'land'      - Emergency land at current location
  'status'    - Show current mission status
  'quit'      - Exit mission control
============================================================
Type your command:
```

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        MISSION PLANNING LAYER                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐     ┌─────────────────────────────────────┐     │
│  │   KML File   │────▶│  NIDAR Path Planning Module         │     │
│  │  (AOI Poly)  │     │  ├─ Extract boundary coordinates    │     │
│  └──────────────┘     │  ├─ Generate lawn-mower pattern     │     │
│                       │  ├─ Calculate optimal swath width   │     │
│                       │  └─ Output ordered GPS waypoints    │     │
│                       └──────────────┬──────────────────────┘     │
│                                      │                             │
│                                      ▼                             │
│                       ┌──────────────────────────────────────┐    │
│                       │   Mission Data (mission_data.py)     │    │
│                       │   ├─ Load waypoints (KML or static) │    │
│                       │   └─ LocationGlobalRelative format  │    │
│                       └──────────────┬───────────────────────┘    │
└────────────────────────────────────────┼───────────────────────────┘
                                         │
┌────────────────────────────────────────┼───────────────────────────┐
│                    MISSION EXECUTION LAYER                          │
├────────────────────────────────────────┴───────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  mission_control.py (Main Orchestrator)                  │     │
│  │  ├─ Preflight checks (GPS, battery, armable)            │     │
│  │  ├─ User confirmation (3-second countdown)              │     │
│  │  ├─ VTOL takeoff (GUIDED mode)                          │     │
│  │  ├─ Upload mission (MAV_CMD_NAV_WAYPOINT)               │     │
│  │  ├─ Switch to AUTO mode                                  │     │
│  │  ├─ Monitor progress                                     │     │
│  │  ├─ Handle abort/RTL commands                            │     │
│  │  └─ Return to launch & VTOL land                         │     │
│  └────────────────┬─────────────────────────────────────────┘     │
│                   │                                                 │
│                   ▼                                                 │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  DroneKit / MAVLink Communication Layer                  │     │
│  │  ├─ vehicle.commands.upload()                            │     │
│  │  ├─ vehicle.mode = VehicleMode("AUTO")                   │     │
│  │  └─ UDP connection to ArduPilot                          │     │
│  └────────────────┬─────────────────────────────────────────┘     │
└────────────────────────────────────────┼───────────────────────────┘
                                         │
┌────────────────────────────────────────┼───────────────────────────┐
│                    AUTOPILOT / VEHICLE LAYER                        │
├────────────────────────────────────────┴───────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  ArduPilot SITL / Real Pixhawk 2.4.8                     │     │
│  │  ├─ ArduPlane QuadPlane firmware                         │     │
│  │  ├─ VTOL state machine (QHOVER ↔ QGUIDED ↔ AUTO)         │     │
│  │  ├─ Waypoint navigation (AUTO mode)                      │     │
│  │  ├─ Position control & stabilization                     │     │
│  │  ├─ Failsafe handling (GPS loss, battery low, RC loss)  │     │
│  │  └─ Motor control & sensor fusion                        │     │
│  └──────────────────────────────────────────────────────────┘     │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Data Flow
1. **KML Input** → NIDAR module extracts polygon boundary
2. **Path Generation** → Lawn-mower coverage pattern with curved turns
3. **Waypoint List** → Ordered GPS coordinates (lat, lon, alt)
4. **Mission Upload** → Converted to MAV_CMD_NAV_WAYPOINT commands
5. **VTOL Takeoff** → Vertical liftoff in GUIDED mode
6. **AUTO Execution** → ArduPilot navigates waypoints in fixed-wing mode
7. **RTL** → Return to launch with automatic VTOL landing

---

## 🔄 How It Works

### 1. Mission Planning (Offline)

```
Google Earth → Draw Polygon → Export as KML → Place in missions/ folder
```

### 2. Path Generation (Automatic)

The NIDAR module:
- Extracts boundary coordinates from KML polygon
- Calculates optimal swath width based on altitude and camera FOV
- Generates lawn-mower pattern with curved turns for smooth VTOL flight
- Outputs ordered waypoint list preserving coverage sequence

### 3. VTOL Mission Execution (Runtime)

```python
# VTOL Mission Flow
waypoints = get_waypoints_from_kml("missions/aoi.kml")

# 1. VTOL Takeoff
vehicle.mode = VehicleMode("GUIDED")
vehicle.simple_takeoff(altitude)
# ArduPilot automatically transitions to fixed-wing

# 2. Upload & Execute Mission
vehicle.commands.upload(convert_to_mavlink(waypoints))
vehicle.mode = VehicleMode("AUTO")
# ArduPilot handles waypoint navigation

# 3. RTL & VTOL Landing
vehicle.mode = VehicleMode("RTL")
# ArduPilot returns home and lands vertically
```

---

## ⚖️ ArduPilot vs PX4: Key Differences

| Aspect | PX4 + ROS2 Offboard | ArduPilot Mission Mode |
|--------|---------------------|------------------------|
| **Control Method** | Continuous setpoint streaming | Upload mission once |
| **Communication** | MAVROS / DDS | Direct MAVLink |
| **Complexity** | High (ROS2 nodes, transformations) | Low (simple Python) |
| **Reliability** | Depends on ROS2 pipeline | Self-contained in autopilot |
| **Failsafe** | Manual handling required | Built-in RTL, LAND |
| **CPU Overhead** | Companion computer required | Autopilot-only |
| **Waypoint Limit** | Limited by streaming rate | Hundreds supported |
| **VTOL Support** | Complex (PX4 VTOL firmware) | Native (ArduPlane QuadPlane) |
| **Mode** | OFFBOARD | AUTO |

**Why ArduPilot Mission Mode for VTOL?**
- Native VTOL support in ArduPlane QuadPlane
- Simpler architecture (no middleware)
- More reliable (autopilot-native execution)
- Better VTOL failsafe integration
- Easier to deploy on real VTOL hardware

---

## 📦 Installation

### Prerequisites

**System Requirements:**
- Ubuntu 24.04 (recommended) or 20.04+
- Python 3.8+
- Git
- 8GB+ RAM (for ArduPilot SITL)

### Step 1: Install ArduPilot SITL

```bash
cd ~
git clone https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git submodule update --init --recursive
Tools/environment_install/install-prereqs-ubuntu.sh -y
```

Add to `~/.bashrc`:
```bash
export PATH=$PATH:$HOME/ardupilot/Tools/autotest
export PATH=/usr/lib/ccache:$PATH
```

Reload:
```bash
source ~/.bashrc
```

### Step 2: Build ArduPlane for VTOL

```bash
cd ~/ardupilot
./waf configure --board=sitl
./waf build --target=bin/arduplane
```

**Verify build:**
```bash
ls -la build/sitl/bin/arduplane
# Should show ~5.5MB executable
```

### Step 3: Install QGroundControl (Optional)

```bash
cd ~/Downloads
wget https://d176tv9ibo4jno.cloudfront.net/latest/QGroundControl.AppImage
chmod +x QGroundControl.AppImage
./QGroundControl.AppImage &
```

### Step 4: Clone This Project

```bash
cd ~
git clone <your-repo-url> ardupilot_anav
cd ardupilot_anav
```

### Step 5: Install Python Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Dependencies installed:**
- DroneKit (from GitHub master - Python 3.12 compatible)
- pymavlink (MAVLink protocol)
- lxml (KML parsing)
- shapely (geometric operations)
- numpy (numerical computations)

---

## 📂 Project Structure

```
ardupilot_anav/
├── README.md                          # Comprehensive documentation
├── requirements.txt                   # Python dependencies
├── mission_control.py                 # Main entry point
├── run_mission.sh                     # 🚀 Automated VTOL launcher
├── view_sitl.sh                       # 👁️ SITL console viewer
├── .gitignore                         # Git ignore rules
│
├── .venv/                             # Python virtual environment
│
├── mission/                           # Mission planning & execution
│   ├── mission_data.py               # Waypoint source (static or KML)
│   ├── waypoint_mission.py           # Mission upload & AUTO mode
│   └── kml_loader.py                 # KML integration module
│
├── safety/                            # Safety systems
│   ├── preflight.py                  # Pre-flight checks (SITL-aware)
│   └── abort.py                      # Emergency procedures (VTOL)
│
├── utils/                             # Helper modules
│   ├── connection.py                 # Vehicle connection
│   └── logger.py                     # Colored console logging
│
├── kml_parsing/                       # NIDAR Path Planning (submodule)
│   └── NIDAR_Path_Planning/
│       ├── main.py                   # Standalone path generator
│       ├── mover.py                  # Coverage path algorithm
│       ├── GPS_to_XY.py              # Coordinate transformations
│       └── calSwath_SP.py            # Swath width calculator
│
├── missions/                          # User KML survey areas
│   └── aoi.kml                       # Example survey area
│
└── examples/                          # Reference examples
    ├── example_survey_area.kml       # Sample KML file
    └── generate_waypoints.py         # Test waypoint generation
```

### Module Descriptions

**mission_control.py**
- Main VTOL mission orchestrator
- Connects to ArduPlane QuadPlane vehicle
- Runs SITL-aware pre-flight checks
- Executes VTOL mission sequence
- Handles abort/RTL commands with proper landing wait

**mission/mission_data.py**
- **Central waypoint source**
- Supports two modes:
  - `MISSION_SOURCE=static`: Hardcoded waypoints (testing)
  - `MISSION_SOURCE=kml`: Load from KML file (production)
- Environment variable controlled

**mission/kml_loader.py**
- Integrates NIDAR path planning module
- Loads KML files and extracts boundaries
- Converts waypoints to DroneKit LocationGlobalRelative format
- Preserves coverage path order for survey missions

**mission/waypoint_mission.py**
- Uploads waypoints as MAVLink NAV_WAYPOINT commands
- Switches to AUTO mode for autonomous execution
- Monitors mission progress and waypoint transitions

**safety/preflight.py**
- Checks GPS fix (≥3D, ≥6 satellites)
- Verifies vehicle armable status
- Validates battery voltage (SITL-aware: skips check in simulation)
- Confirms home location set

**safety/abort.py**
- Emergency LAND at current position (VTOL descent)
- RTL (Return to Launch with VTOL landing)
- Monitors landing completion before shutdown

---

## 🎯 Running the System

### Automated Mission (Recommended)

```bash
cd ~/ardupilot_anav
./run_mission.sh
```

**Script workflow:**
1. Lists available KML files in `missions/` and `kml_parsing/NIDAR_Path_Planning/`
2. Prompts for KML file selection
3. Prompts for flight altitude (meters)
4. Generates coverage waypoints using NIDAR algorithm
5. Starts ArduPlane SITL with QuadPlane configuration
6. Launches MAVProxy for ground station connectivity
7. Executes VTOL mission with real-time monitoring
8. Provides interactive abort interface

### Manual Mode (Advanced)

**Terminal 1: Start ArduPilot SITL**
```bash
cd ~/ardupilot
./build/sitl/bin/arduplane \
    --model quadplane \
    --speedup 1 \
    --home 28.408764,77.524207,0,0 \
    --sim-address=127.0.0.1 \
    -I0
```

**Terminal 2: Run Mission**
```bash
cd ~/ardupilot_anav
source .venv/bin/activate

# For KML mission
export MISSION_SOURCE=kml
export KML_FILE=missions/aoi.kml
export KML_ALTITUDE=15.24
python3 mission_control.py --connect udp:127.0.0.1:14551
```

### Environment Variables

| Variable | Values | Default | Description |
|----------|--------|---------|-------------|
| `MISSION_SOURCE` | `static`, `kml` | `static` | Waypoint source mode |
| `KML_FILE` | Path to .kml file | `missions/aoi.kml` | Survey area boundary |
| `KML_ALTITUDE` | Meters (float) | `15.24` | Flight altitude AGL |

### View SITL Console

```bash
./view_sitl.sh
```

Shows real-time ArduPlane SITL console output for debugging VTOL operations.

---

## 🎮 Mission Control Interface

During mission execution, you have access to an interactive command interface:

```
🚁 MISSION CONTROL INTERFACE
============================================================
Commands:
  'abort'     - Return to launch (RTL with VTOL landing)
  'land'      - Emergency land at current location
  'status'    - Show current mission status
  'quit'      - Exit mission control
============================================================
Type your command:
```

**Safety Features:**
- 🔋 **Battery Monitoring**: Automatic RTL when battery ≤ 15%, warning at ≤ 25%
- 🚨 **Abort Commands**:
  - `abort` = Return to launch with VTOL landing
  - `land` = Emergency VTOL land at current position
- 📊 **Status Monitoring**: Real-time battery, altitude, position, and mode updates
- 🛡️ **Failsafe Integration**: Works with ArduPilot's built-in VTOL failsafes

---

## ⚙️ Mission Configuration

### KML File Format

Your KML files should contain a single polygon defining the survey area:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Placemark>
    <Polygon>
      <outerBoundaryIs>
        <LinearRing>
          <coordinates>
            77.524200,28.408700,0
            77.526300,28.409600,0
            77.528600,28.408000,0
            77.527200,28.406300,0
            77.524200,28.408700,0
          </coordinates>
        </LinearRing>
      </outerBoundaryIs>
    </Polygon>
  </Placemark>
</kml>
```

### Altitude Settings

- **Flight Altitude**: Set via `KML_ALTITUDE` environment variable
- **Units**: Meters above ground level (AGL)
- **Typical Range**: 10-50 meters depending on survey requirements
- **Swath Width**: Automatically calculated based on altitude and camera FOV

### Waypoint Generation

The NIDAR algorithm generates:
- **Lawn-mower pattern** for complete area coverage
- **Curved turns** for smooth VTOL flight
- **Optimal overlap** to ensure no gaps
- **Ordered waypoints** preserving survey sequence

---

## 🛡️ Safety Features

### Pre-flight Checks
- ✅ **GPS Fix**: 3D fix with ≥6 satellites
- ✅ **Vehicle Armable**: EKF healthy, no failsafes active
- ✅ **Battery Voltage**: ≥10.5V (real hardware) or SITL-aware bypass
- ✅ **Home Location**: Properly set from first waypoint

### In-flight Safety
- 🔋 **Battery Failsafe**: Automatic RTL at ≤15%, warning at ≤25%
- 🚨 **Abort Interface**: Interactive commands for emergency response
- 📡 **Connection Monitoring**: Detects communication loss
- 🛩️ **VTOL Failsafes**: ArduPilot's built-in quadplane protections

### Landing Confirmation
- ✅ **Altitude Monitoring**: Confirms descent to ground level
- ✅ **Disarm Verification**: Ensures motors are safely disabled
- ✅ **Connection Cleanup**: Proper MAVLink disconnection

---

## 🚁 Real Hardware Deployment

### Hardware Requirements
- **Flight Controller**: Pixhawk 2.4.8
- **Firmware**: ArduPlane QuadPlane
- **Airframe**: VTOL capable (quadplane configuration)
- **Telemetry**: MAVLink-compatible radio
- **GPS**: High-quality GPS with compass
- **Power Module**: For battery voltage monitoring

### Pre-flight Setup
1. **Load ArduPlane firmware** on Pixhawk using Mission Planner/QGC
2. **Configure QuadPlane parameters** for your airframe
3. **Set up failsafes** (RTL on low battery, RC loss)
4. **Calibrate sensors** (accelerometer, compass, RC)
5. **Test VTOL transitions** in manual modes

### Mission Execution
```bash
# On real hardware, change connection string
python3 mission_control.py --connect /dev/ttyACM0
# Or for telemetry radio:
python3 mission_control.py --connect udp:192.168.1.100:14550
```

### Important Notes
- ⚠️ **Test in SITL first** - Never fly untested code
- ⚠️ **Check battery monitoring** - Real hardware requires proper voltage sensing
- ⚠️ **Verify GPS accuracy** - Survey-grade GPS recommended for mapping
- ⚠️ **Test VTOL transitions** - Ensure stable quadplane operation

---

## 🔧 Troubleshooting

### Common Issues

#### Problem: "No such file or directory: arduplane"

**Cause:** ArduPlane not built for SITL

**Solution:**
```bash
cd ~/ardupilot
./waf configure --board=sitl
./waf build --target=bin/arduplane
```

#### Problem: Battery check fails (0.0V)

**Cause:** SITL doesn't simulate battery voltage

**Solution:** Code automatically detects SITL and bypasses battery check

#### Problem: Connection refused to tcp:127.0.0.1:5760

**Cause:** SITL failed to start or MAVProxy not running

**Solution:**
```bash
# Check SITL process
ps aux | grep arduplane

# Check MAVProxy
ps aux | grep mavproxy

# Restart SITL
./run_mission.sh
```

#### Problem: Vehicle not armable

**Cause:** EKF not ready, GPS issues, or pre-arm checks failing

**Solution:**
- Wait for GPS lock (10+ satellites)
- Check EKF status in SITL console
- Verify home location is set

#### Problem: Mission doesn't start

**Cause:** Mode change failed or mission upload error

**Solution:**
```bash
# Check ArduPilot logs
tail -f /tmp/ardupilot_sitl.log

# Verify mission uploaded
python3 -c "
import dronekit
vehicle = dronekit.connect('udp:127.0.0.1:14551')
print(f'Mission: {vehicle.commands.count} waypoints')
"
```

#### Problem: VTOL transition issues

**Cause:** QuadPlane parameters not optimized

**Solution:**
- Check Q_TRANSITION_MS parameter
- Verify airspeed settings
- Test manual transitions first

### Logs for Debugging

**ArduPilot SITL logs:**
```bash
tail -f /tmp/ardupilot_sitl.log
```

**MAVProxy logs:**
```bash
tail -f /tmp/mavproxy.log
```

**Mission script logs:**
- Console output with color-coded status
- Check for error messages during execution

### Getting Help

1. **Check the logs** - Most issues are logged with clear error messages
2. **Verify SITL is running** - Use `ps aux | grep arduplane`
3. **Test connection** - Use QGroundControl to verify MAVLink connectivity
4. **Check GPS** - Ensure good satellite count and HDOP

---

## 🤝 Contributing

### Development Setup

1. **Fork and clone** the repository
2. **Create a feature branch**: `git checkout -b feature/your-feature`
3. **Install development dependencies**
4. **Test in SITL** before committing
5. **Follow the existing code style**

### Testing

```bash
# Run waypoint generation test
cd ~/ardupilot_anav
source .venv/bin/activate
python3 examples/generate_waypoints.py

# Test mission control (requires SITL running)
python3 mission_control.py --connect udp:127.0.0.1:14551
```

### Code Standards

- **Python**: PEP 8 compliant
- **Documentation**: Comprehensive docstrings
- **Error Handling**: Graceful failure with clear messages
- **Logging**: Use the provided logger utility
- **Safety**: Never compromise safety features

### Pull Request Process

1. **Update documentation** for any new features
2. **Add tests** for new functionality
3. **Ensure SITL compatibility**
4. **Test on real hardware** if possible
5. **Update this README** with any new features

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **ArduPilot Community** - For the excellent autopilot firmware
- **DroneKit** - For the Python MAVLink library
- **NIDAR Research Group** - For the coverage path planning algorithm
- **Open Source Community** - For the tools and libraries that make this possible

---

**Happy Flying! 🚁✨**

*Built with ❤️ for autonomous VTOL survey operations*
