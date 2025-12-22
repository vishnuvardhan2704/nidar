#!/bin/bash

# SITL Console Viewer
# Shows SITL console output in real-time

echo "SITL Console Viewer"
echo "==================="
echo ""

if [ ! -f /tmp/ardupilot_sitl.log ]; then
    echo "No SITL log found. Start SITL first with ./run_mission.sh"
    exit 1
fi

echo "Showing SITL console output (Ctrl+C to exit):"
echo ""

# Show last 20 lines then follow
tail -20 /tmp/ardupilot_sitl.log
echo ""
echo "--- Following live output ---"
tail -f /tmp/ardupilot_sitl.log