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

**Solution:** Fixed in code - SITL detection automatically bypasses battery check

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

## 🚀 Quick Start

### 1. Prerequisites
```bash
# Ubuntu 24.04 / 22.04 / 20.04
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git
```

### 2. Clone and Setup
```bash
git clone <your-repo-url> ardupilot_anav
cd ardupilot_anav

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Install ArduPilot SITL
```bash
cd ~
git clone https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git submodule update --init --recursive
Tools/environment_install/install-prereqs-ubuntu.sh -y
. ~/.profile
cd ~/ardupilot_anav
```

### 4. Run Mission (Automated - Recommended)

**Option A: Single Script (One Terminal)**

*Note: This may not work in all environments due to background process handling*

```bash
./run_mission.sh
```

**Option B: Two Scripts (More Reliable - Recommended)**

**Terminal 1: Start SITL**
```bash
./start_sitl.sh
# For KML mission, pass first waypoint as location:
# ./start_sitl.sh 17.382500,78.486500,0,0
```

**Terminal 2: Run Mission** 
```bash
./start_mission.sh
```

The scripts will:
1. ✅ Prompt for mission mode (static or KML)
2. 📁 Prompt for KML file path (if KML mode)
3. 📐 Prompt for flight altitude
4. 🎯 Execute autonomous mission

**Example interaction:**
```
Select mode [1 or 2]: 2
Enter KML file path: kml_parsing/NIDAR_Path_Planning/mission_area_aoi_2.kml
Enter flight altitude in meters [default: 15.24]: 20
```

### 5. Manual Mode (Advanced)

If you prefer manual control:

**Terminal 1: Start ArduPilot SITL**
```bash
cd ~/ardupilot
Tools/autotest/sim_vehicle.py -v ArduCopter --console --map --out=udp:127.0.0.1:14551
```

**Terminal 2: Run Mission**
```bash
cd ~/ardupilot_anav
source .venv/bin/activate

# For static waypoints
python3 mission_control.py

# For KML mission
export MISSION_SOURCE=kml
export KML_FILE=missions/aoi.kml
export KML_ALTITUDE=15.24
python3 mission_control.py
```

### 6. View SITL Console (If Needed)
```bash
./view_sitl.sh
```
Shows real-time SITL console output for debugging.

### 7. Mission Control Interface

During mission execution, you have access to an interactive command interface:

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

**Safety Features:**
- 🔋 **Battery Monitoring**: Automatic RTL when battery ≤ 15%, warning at ≤ 25%
- 🚨 **Abort Commands**: 
  - `abort` = Return to launch
  - `land` = Emergency land at current position
- 📊 **Status Monitoring**: Real-time battery, altitude, and position updates
- 🛡️ **Failsafe Integration**: Works with ArduPilot's built-in failsafes

### Environment Variables Reference
| Variable | Values | Default | Description |
|----------|--------|---------|-------------|
| `MISSION_SOURCE` | `static`, `kml` | `static` | Waypoint source mode |
| `KML_FILE` | Path to .kml file | `missions/aoi.kml` | Survey area boundary |
| `KML_ALTITUDE` | Meters (float) | `15.24` | Flight altitude AGL |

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
│  │  ├─ Arm & takeoff (GUIDED mode)                         │     │
│  │  ├─ Upload mission (MAV_CMD_NAV_WAYPOINT)               │     │
│  │  ├─ Switch to AUTO mode                                  │     │
│  │  ├─ Monitor progress                                     │     │
│  │  ├─ Handle abort/RTL commands                            │     │
│  │  └─ Return to launch & land                              │     │
│  └────────────────┬─────────────────────────────────────────┘     │
│                   │                                                 │
│                   ▼                                                 │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  DroneKit / MAVLink Communication Layer                  │     │
│  │  ├─ vehicle.commands.upload()                            │     │
│  │  ├─ vehicle.mode = VehicleMode("AUTO")                   │     │
│  │  └─ UDP/TCP connection to ArduPilot                      │     │
│  └────────────────┬─────────────────────────────────────────┘     │
└────────────────────────────────────────┼───────────────────────────┘
                                         │
┌────────────────────────────────────────┼───────────────────────────┐
│                    AUTOPILOT / VEHICLE LAYER                        │
├────────────────────────────────────────┴───────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────────────────────────────────┐     │
│  │  ArduPilot SITL / Real Pixhawk 2.4.8                     │     │
│  │  ├─ EKF3 (Extended Kalman Filter)                        │     │
│  │  ├─ Flight mode state machine                            │     │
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
5. **AUTO Execution** → ArduPilot navigates waypoints sequentially
6. **Completion** → Automatic RTL and landing

---

## 🔄 How It Works

### 1. Mission Planning (Offline)

```
Google Earth → Draw Polygon → Export as KML → Place in missions/ folder
```

### 2. Path Generation (Automatic)

The NIDAR module:
- Extracts boundary coordinates from KML
- Calculates optimal swath width based on altitude and camera FOV
- Generates lawn-mower pattern with curved turns for smooth flight
- Outputs ordered waypoint list preserving coverage sequence

### 3. Mission Execution (Runtime)

```python
# Simplified flow
waypoints = get_waypoints_from_kml("missions/aoi.kml")
vehicle.commands.upload(convert_to_mavlink(waypoints))
vehicle.mode = "AUTO"
# ArduPilot handles the rest!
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
| **Mode** | OFFBOARD | AUTO |

**Why ArduPilot Mission Mode?**
- Simpler architecture (no middleware)
- More reliable (autopilot-native execution)
- Lower latency (no ROS2 message pipeline)
- Better failsafe integration
- Easier to deploy on real hardware

---

## 📦 Installation

### Prerequisites

**System Requirements:**
- Ubuntu 24.04 (recommended) or 20.04+
- Python 3.8+
- Git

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

### Step 2: Install QGroundControl (Optional)

```bash
cd ~/Downloads
wget https://d176tv9ibo4jno.cloudfront.net/latest/QGroundControl.AppImage
chmod +x QGroundControl.AppImage
```

### Step 3: Clone This Project

```bash
cd ~
git clone <your-repo-url> ardupilot_anav
cd ardupilot_anav
```

### Step 4: Install Python Dependencies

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
├── run_mission.sh                     # 🚀 Automated launcher script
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
│   ├── preflight.py                  # Pre-flight checks
│   └── abort.py                      # Emergency procedures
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
- Main orchestrator
- Connects to vehicle
- Runs pre-flight checks
- Executes mission sequence
- Handles abort/RTL commands

**mission/mission_data.py**
- **Central waypoint source**
- Supports two modes:
  - `MISSION_SOURCE=static`: Hardcoded waypoints (testing)
  - `MISSION_SOURCE=kml`: Load from KML file (production)
- Environment variable controlled

**mission/kml_loader.py** (NEW)
- Integrates NIDAR path planning module
- Loads KML files
- Converts waypoints to DroneKit format
- Preserves coverage path order

**mission/waypoint_mission.py**
- Uploads waypoints as MAVLink commands
- Switches to AUTO mode
- Monitors mission progress

**safety/preflight.py**
- Checks GPS fix (≥3D)
- Verifies vehicle armable
- Validates battery voltage
- Confirms home location set

**safety/abort.py**
- Emergency LAND at current position
- RTL (Return to Launch)
- Forced disarm (if needed)

**kml_parsing/NIDAR_Path_Planning/**
- Existing coverage path planning module
- **Do not modify this folder**
- Used as a library by kml_loader.py

---

## 🚀 Running the System

### Terminal Setup (3 Terminals)

#### Terminal 1: Start ArduPilot SITL

```bash
cd ~/ardupilot
Tools/autotest/sim_vehicle.py -v ArduCopter \
  --console --map \
  --out=udp:127.0.0.1:14551 \
  --location=-35.3632607,149.1652351,584,0
```

**Location Explained:**
- Latitude: -35.3632607
- Longitude: 149.1652351
- Altitude MSL: 584m
- Heading: 0°

**For KML missions:** Set `--location` near your AOI centroid.

**Wait for GPS lock** (~30 seconds):
```
AP: EKF3 IMU0 origin set
AP: EKF3 IMU1 origin set
```

#### Terminal 2: Launch QGroundControl (Optional)

```bash
~/Downloads/QGroundControl.AppImage
```

QGC auto-connects to UDP 14550.

#### Terminal 3: Run Mission

**For Static Waypoints (Testing):**
```bash
cd ~/ardupilot_anav
source .venv/bin/activate
python3 mission_control.py
```

**For KML-Based Mission (Production):**
```bash
cd ~/ardupilot_anav
source .venv/bin/activate
export MISSION_SOURCE=kml
export KML_FILE=missions/aoi.kml
export KML_ALTITUDE=15.24
python3 mission_control.py
```

---

## 🗺️ Mission Configuration

### Option 1: Static Waypoints (Testing)

Edit [mission/mission_data.py](mission/mission_data.py):

```python
waypoints = [
    LocationGlobalRelative(-35.3632607, 149.1652351, 10.0),
    LocationGlobalRelative(-35.3633757, 149.1654851, 10.0),
    # Add more waypoints...
]
```

### Option 2: KML-Based Mission (Production)

**Step 1: Create KML in Google Earth**

1. Open Google Earth
2. Use polygon tool to draw your survey area
3. Right-click → "Save Place As..."
4. Save as `my_survey.kml`

**Step 2: Place KML in missions folder**

```bash
cp ~/Downloads/my_survey.kml ~/ardupilot_anav/missions/
```

**Step 3: Set environment variables**

```bash
export MISSION_SOURCE=kml
export KML_FILE=missions/my_survey.kml
export KML_ALTITUDE=20.0  # meters above home
```

**Step 4: Run mission**

```bash
python3 mission_control.py
```

### KML Mission Parameters

- **MISSION_SOURCE**: `static` or `kml`
- **KML_FILE**: Path to KML file (relative to project root)
- **KML_ALTITUDE**: Flight altitude in meters (above home position)

### Coverage Path Configuration

The NIDAR module automatically calculates:
- **Swath Width**: Based on altitude and camera FOV (57° default)
- **Overlap**: 25% between passes
- **Turn Style**: Curved turns for smooth flight

To modify FOV or overlap, edit `kml_parsing/NIDAR_Path_Planning/mover.py`:

```python
_, pass_spacing = calculate_pass_spacing(
    altitude_m=altitude_m,
    fov_deg=57,        # Change camera FOV here
    overlap=0.25        # Change overlap percentage
)
```

---

## 📐 Coordinate Systems

### Global Coordinates (WGS84)

All waypoints use **WGS84 decimal degrees**:
- **Latitude**: -90° to +90° (South to North)
- **Longitude**: -180° to +180° (West to East)

### Altitude Reference

**ArduPilot uses two altitude modes:**

1. **Global (MSL)**: Meters above mean sea level
2. **Relative**: Meters above home position

**This project uses RELATIVE altitude exclusively:**
```python
LocationGlobalRelative(lat, lon, altitude_above_home)
```

**MAVLink Frame:**
```
MAV_FRAME_GLOBAL_RELATIVE_ALT
```

### Conversion Guide

| Approximate Distance | Latitude Change | Longitude Change (at equator) |
|---------------------|-----------------|-------------------------------|
| 1 meter | 0.000009° | 0.000009° |
| 10 meters | 0.00009° | 0.00009° |
| 100 meters | 0.0009° | 0.0009° |
| 1 kilometer | 0.009° | 0.009° |

**Note:** Longitude degrees represent smaller ground distances at higher latitudes.

---

## ⏱️ Mission Execution Timeline

### Phase 1: Startup & Connection (5-10 seconds)

```
[INFO] Connecting to vehicle on: udp:127.0.0.1:14551
[SUCCESS] Connected to vehicle
[INFO] Autopilot Firmware Version: APM:Copter-4.5.0
```

### Phase 2: Pre-Flight Checks (5-60 seconds)

```
════════════════════════════════════════
PRE-FLIGHT CHECKS
════════════════════════════════════════
[INFO] Checking GPS fix...
[SUCCESS] GPS OK: 10 satellites, fix type 6
[INFO] Waiting for vehicle to be armable...
[SUCCESS] Vehicle is armable
[INFO] Checking battery status...
[SUCCESS] Battery OK: 12.6V, 86%
[INFO] Waiting for home location...
[SUCCESS] Home location set: (-35.363262, 149.165237, 584.08m)
[SUCCESS] All pre-flight checks passed
```

### Phase 3: Mission Upload (1-2 seconds)

```
════════════════════════════════════════
MISSION UPLOAD
════════════════════════════════════════
[INFO] Mission: 45 waypoints (coverage path) at ~15.2m altitude
[INFO] Uploading mission with 45 waypoints...
  WP1: (17.382500, 78.486500, 15.24m) [hover 5s]
  WP2: (17.382520, 78.486780, 15.24m) [hover 5s]
  ...
[SUCCESS] Mission uploaded: 45 waypoints
```

### Phase 4: Auto-Start Countdown (3 seconds)

```
════════════════════════════════════════
AUTO-START SEQUENCE
════════════════════════════════════════
[INFO] Mission ready - starting in 3 seconds...
[INFO] Takeoff altitude: 15.2m
[INFO] Waypoints: 45 (5-second hover at each)
[INFO] Starting in 3...
[INFO] Starting in 2...
[INFO] Starting in 1...
```

### Phase 5: Arm & Takeoff (10-30 seconds)

```
════════════════════════════════════════
ARMING AND TAKEOFF
════════════════════════════════════════
[INFO] Setting GUIDED mode...
[SUCCESS] GUIDED mode set
[INFO] Arming motors...
[SUCCESS] Vehicle armed
[STATE] Taking off to 15.2m...
[INFO] Altitude: 1.2m / 15.2m
[INFO] Altitude: 5.8m / 15.2m
[INFO] Altitude: 12.4m / 15.2m
[SUCCESS] Reached target altitude: 15.1m
```

### Phase 6: Autonomous Navigation (Duration varies)

```
════════════════════════════════════════
AUTONOMOUS NAVIGATION
════════════════════════════════════════
[STATE] Waypoint 1/45 | Alt: 15.2m | Speed: 3.5m/s
[STATE] Waypoint 5/45 | Alt: 15.3m | Speed: 4.2m/s
[STATE] Waypoint 15/45 | Alt: 15.1m | Speed: 3.8m/s
...
[SUCCESS] Mission complete - all waypoints reached
```

### Phase 7: Return to Launch (30-60 seconds)

```
════════════════════════════════════════
MISSION COMPLETE - RETURNING HOME
════════════════════════════════════════
[WARNING] Initiating Return to Launch
[STATE] RTL mode activated - returning to home position
[INFO] Distance to home: 120m
[INFO] Distance to home: 45m
[INFO] Distance to home: 12m
[STATE] Descending at home location...
[STATE] LAND mode activated - descending at current position
[SUCCESS] Landed safely - motors disarmed
[SUCCESS] Mission completed successfully!
```

**Total Mission Time Example:**
- 45 waypoints × (5s hover + 8s flight) = ~10 minutes
- + 2 minutes RTL and landing
- **Total: ~12 minutes**

---

## 🛡️ Safety Features

### Abort Command (Emergency Land)

**Trigger:** Type `abort` in mission terminal at any time

**Behavior:**
1. Immediately capture abort flag
2. Switch to LAND mode
3. Descend at current position
4. Disarm after landing

**Use case:** Obstacle detected, weather change, equipment malfunction

```bash
[WARNING] ⚠️  ABORT COMMAND RECEIVED!
[WARNING] EMERGENCY ABORT - Switching to LAND mode
[STATE] LAND mode activated - descending at current position
```

### Return to Launch (RTL)

**Automatic RTL triggers:**
- Mission completion (normal)
- RC signal loss (failsafe)
- Battery low (configurable threshold)

**Manual RTL:**
- Not exposed in current CLI (can be added)
- Available via QGroundControl

**Behavior:**
1. Climb to RTL_ALT (default 15m)
2. Fly direct to home position
3. Descend and land
4. Auto-disarm

### Pre-Flight Checks

**Mandatory checks before arming:**
- ✅ GPS fix ≥ 3D (6+ satellites recommended)
- ✅ Vehicle is armable
- ✅ Battery voltage > 11.0V
- ✅ Home location set
- ✅ EKF variance acceptable

**Check timeout:** 60 seconds for GPS lock

### Failsafe Integration

ArduPilot provides built-in failsafes:
- **GPS Loss**: RTL or LAND (configurable)
- **RC Loss**: RTL after timeout
- **Battery Low**: RTL at 10.5V (configurable)
- **GCS Loss**: Continue mission or RTL
- **EKF Failure**: LAND immediately

**Configure in ArduPilot parameters via QGC.**

---

## 🔧 Real Hardware Deployment

### Target Hardware

- **Flight Controller**: Pixhawk 2.4.8
- **Firmware**: ArduCopter 4.3.0+
- **GPS**: NEO-M8N or better
- **Battery**: 4S LiPo (14.8V)
- **Frame**: 450-550mm quadcopter

### Step 1: Flash ArduCopter Firmware

Using Mission Planner or QGroundControl:
1. Connect Pixhawk via USB
2. Flash latest stable ArduCopter
3. Perform radio calibration
4. Calibrate accelerometer, compass, ESCs
5. Configure failsafe actions

### Step 2: Verify Sensors

```bash
# In Mission Planner/QGC
- GPS: Green (3D fix, 10+ sats)
- EKF: Green (good variance)
- Battery: Correct voltage reading
- RC: All channels responding
```

### Step 3: Update Connection String

Edit [mission_control.py](mission_control.py) or use command-line arg:

```python
# SITL (simulation)
connection_string = 'udp:127.0.0.1:14551'

# Real hardware (Pixhawk via USB)
connection_string = '/dev/ttyACM0'

# Real hardware (Pixhawk via telemetry)
connection_string = '/dev/ttyUSB0'  # or COM4 on Windows

# WiFi telemetry
connection_string = 'udp:192.168.1.100:14550'
```

**Command-line override:**
```bash
python3 mission_control.py --connect /dev/ttyACM0
```

### Step 4: Update Mission Waypoints

**For real survey:**
1. Fly manually to survey area
2. Note GPS coordinates (or use phone/Google Maps)
3. Create KML polygon in Google Earth
4. Place KML in `missions/` folder
5. Set `--location` in SITL to match (for simulation testing)

### Step 5: Ground Testing

**Before first flight:**
1. Props OFF
2. Run mission script
3. Verify arm/disarm works
4. Check all modes transition correctly
5. Test abort command

### Step 6: First Flight (Hover Test)

1. Create 1-waypoint mission at 5m altitude
2. Fly in open area with GPS visibility
3. Verify AUTO mode navigation
4. Test abort → land
5. Inspect logs for anomalies

### Step 7: Full Mission

1. Upload real survey mission
2. Pre-flight briefing with observers
3. Confirm abort procedures
4. Monitor in QGroundControl
5. Download logs after flight

---

## 🐛 Troubleshooting

### Problem: "No module named 'dronekit'"

**Solution:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Problem: GPS timeout / No fix

**Cause:** SITL takes 30-60s to simulate GPS lock

**Solution:**
- Wait longer (up to 60s)
- Check for "EKF3 IMU0 origin set" message
- Verify `--location` coordinates are valid

### Problem: "Vehicle not armable"

**Cause:** Pre-arm checks failing

**Solution:**
```bash
# In MAVProxy console:
arm throttle
# Read error message
# Common issues:
# - GPS not locked
# - Compass not calibrated (real hardware)
# - Battery voltage too low
# - RC not configured
```

### Problem: Mission waypoints not uploading

**Cause:** Commands not clearing properly

**Solution:**
```python
# In waypoint_mission.py, ensure:
cmds = self.vehicle.commands
cmds.clear()
cmds.upload()  # Force upload
```

### Problem: KML file not found

**Error:**
```
FileNotFoundError: KML file not found: missions/aoi.kml
```

**Solution:**
```bash
# Check file exists
ls missions/aoi.kml

# Verify path is relative to project root
cd ~/ardupilot_anav
python3 mission_control.py
```

### Problem: Connection timeout to vehicle

**Cause:** SITL not running or wrong port

**Solution:**
```bash
# Verify SITL is running
ps aux | grep arducopter

# Check connection string
python3 mission_control.py --connect udp:127.0.0.1:14551

# For real hardware:
ls /dev/ttyACM*  # Should show Pixhawk
python3 mission_control.py --connect /dev/ttyACM0
```

### Problem: Coverage path has gaps

**Cause:** Swath width too large or overlap too small

**Solution:**
Edit `kml_parsing/NIDAR_Path_Planning/mover.py`:
```python
_, pass_spacing = calculate_pass_spacing(
    altitude_m=altitude_m,
    fov_deg=57,
    overlap=0.30  # Increase from 0.25 to 0.30
)
```

### Logs for Debugging

**ArduPilot logs:**
```bash
# SITL logs in:
~/ardupilot/logs/

# Real hardware logs:
# Download via Mission Planner or QGC
```

**Mission script logs:**
- Console output (color-coded)
- Add `--verbose` flag for DEBUG level (can be implemented)

---

## 📄 License

This project is licensed under the MIT License.

---

**Happy Flying! 🚁**
