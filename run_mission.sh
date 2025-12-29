#!/bin/bash

# Complete Autonomous Mission Launcher
# Handles KML parsing, SITL startup, and mission execution

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}   ArduPilot Autonomous Survey Mission${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo ""

# Step 1: Get KML file
echo -e "${YELLOW}[1/5] KML File Selection${NC}"
echo ""
echo "Available KML files:"
find missions kml_parsing/NIDAR_Path_Planning -name "*.kml" -type f 2>/dev/null | nl
echo ""
read -p "Enter KML file path: " KML_FILE

if [ ! -f "$KML_FILE" ]; then
    echo -e "${RED}ERROR: KML file not found: $KML_FILE${NC}"
    exit 1
fi

# Step 2: Get altitude
echo ""
read -p "Enter flight altitude in meters [15]: " ALTITUDE
ALTITUDE=${ALTITUDE:-15}

export MISSION_SOURCE=kml
export KML_FILE="$KML_FILE"
export KML_ALTITUDE="$ALTITUDE"

echo -e "${GREEN}✓ Configuration:${NC}"
echo "  KML: $KML_FILE"
echo "  Altitude: ${ALTITUDE}m"

# Step 3: Generate waypoints and get home location
echo ""
echo -e "${YELLOW}[2/5] Generating Waypoints${NC}"
source venv/bin/activate

python3 << EOF
import sys
sys.path.insert(0, '$PROJECT_DIR')
from mission.kml_loader import load_waypoints_from_kml

try:
    waypoints = load_waypoints_from_kml('$KML_FILE', $ALTITUDE)
    if not waypoints:
        print("ERROR: No waypoints generated", file=sys.stderr)
        sys.exit(1)
    
    first = waypoints[0]
    print(f"GENERATED:{len(waypoints)} waypoints")
    print(f"HOME:{first.lat},{first.lon},0,0")
    
except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    sys.exit(1)
EOF

if [ $? -ne 0 ]; then
    echo -e "${RED}Failed to generate waypoints${NC}"
    exit 1
fi

# Parse output
WAYPOINT_INFO=$(python3 << EOF
import sys
sys.path.insert(0, '$PROJECT_DIR')
from mission.kml_loader import load_waypoints_from_kml
waypoints = load_waypoints_from_kml('$KML_FILE', $ALTITUDE)
first = waypoints[0]
print(f"{len(waypoints)}")
print(f"{first.lat},{first.lon},0,0")
EOF
)

NUM_WAYPOINTS=$(echo "$WAYPOINT_INFO" | head -1)
HOME_LOCATION=$(echo "$WAYPOINT_INFO" | tail -1)

echo -e "${GREEN}✓ Generated $NUM_WAYPOINTS waypoints${NC}"
echo -e "${GREEN}✓ Home location: $HOME_LOCATION${NC}"

# Step 4: Kill existing SITL
echo ""
echo -e "${YELLOW}[3/5] Cleaning Up${NC}"
pkill -9 -f arduplane 2>/dev/null || true
pkill -9 -f sim_vehicle 2>/dev/null || true
pkill -9 -f MAVProxy 2>/dev/null || true
sleep 2
echo -e "${GREEN}✓ Cleanup complete${NC}"

# Step 5: Start SITL
echo ""
echo -e "${YELLOW}[4/5] Starting ArduPilot SITL${NC}"
echo "  Home: $HOME_LOCATION"
echo "  Outputs: udp:127.0.0.1:14550 (QGC), udp:127.0.0.1:14551 (DroneKit)"
echo ""

# Deactivate any venv - SITL needs system Python
deactivate 2>/dev/null || true
export PATH=/usr/bin:/bin:/usr/local/bin:/usr/sbin:/sbin:$PATH

cd ~/ardupilot

# Start SITL directly (bypass sim_vehicle.py terminal issues)
/home/shaik-abdullah/ardupilot/build/sitl/bin/arduplane \
    --model quadplane \
    --speedup 1 \
    --slave 0 \
    --defaults /home/shaik-abdullah/ardupilot/Tools/autotest/default_params/quadplane.parm \
    --sim-address=127.0.0.1 \
    -I0 \
    --home "$HOME_LOCATION" \
    > /tmp/ardupilot_sitl.log 2>&1 &

SITL_PID=$!

# Start MAVProxy separately for UDP outputs
mavproxy.py \
    --master tcp:127.0.0.1:5760 \
    --sitl 127.0.0.1:5501 \
    --out udp:127.0.0.1:14550 \
    --out udp:127.0.0.1:14551 \
    --daemon \
    > /tmp/mavproxy.log 2>&1 &

MAVPROXY_PID=$!
cd "$PROJECT_DIR"

echo -e "${GREEN}✓ SITL started (PID: $SITL_PID)${NC}"
echo "  Logs: /tmp/ardupilot_sitl.log"

# Wait for SITL to be ready
echo ""
echo -n "Waiting for SITL initialization"
for i in {1..120}; do
    if grep -q "EKF3 IMU0 origin set" /tmp/ardupilot_sitl.log 2>/dev/null; then
        echo ""
        echo -e "${GREEN}✓ SITL ready (EKF initialized)${NC}"
        break
    fi
    
    if ! ps -p $SITL_PID > /dev/null 2>&1; then
        echo ""
        echo -e "${RED}ERROR: SITL crashed during startup${NC}"
        tail -20 /tmp/ardupilot_sitl.log
        tail -20 /tmp/mavproxy.log
        exit 1
    fi
    
    echo -n "."
    sleep 1
    
    if [ $i -eq 120 ]; then
        echo ""
        echo -e "${YELLOW}WARNING: Timeout waiting for EKF. Proceeding anyway...${NC}"
    fi
done

# Additional wait for GPS and other systems
echo -n "Waiting for GPS lock and system stabilization"
for i in {1..60}; do
    if grep -q "GPS lock" /tmp/ardupilot_sitl.log 2>/dev/null || grep -q "GPS OK" /tmp/ardupilot_sitl.log 2>/dev/null; then
        echo ""
        echo -e "${GREEN}✓ GPS ready${NC}"
        break
    fi
    
    echo -n "."
    sleep 1
    
    if [ $i -eq 60 ]; then
        echo ""
        echo -e "${YELLOW}WARNING: GPS not confirmed. Proceeding anyway...${NC}"
    fi
done

sleep 5

# Cleanup function
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down SITL and MAVProxy...${NC}"
    kill $SITL_PID 2>/dev/null || true
    kill $MAVPROXY_PID 2>/dev/null || true
    pkill -9 -f arducopter 2>/dev/null || true
    pkill -9 -f mavproxy 2>/dev/null || true
    echo -e "${GREEN}✓ Cleanup complete${NC}"
}

trap cleanup EXIT INT TERM

# Step 6: Run mission
echo ""
echo -e "${YELLOW}[5/5] Running Mission${NC}"
echo ""
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo ""

source venv/bin/activate
python3 mission_control.py

MISSION_EXIT=$?

echo ""
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"

if [ $MISSION_EXIT -eq 0 ]; then
    echo -e "${GREEN}✓ Mission completed successfully${NC}"
else
    echo -e "${RED}✗ Mission failed (exit code: $MISSION_EXIT)${NC}"
    echo ""
    echo "Last 30 lines of SITL log:"
    tail -30 /tmp/ardupilot_sitl.log
fi

echo ""
