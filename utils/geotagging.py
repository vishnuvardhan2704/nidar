import json
import time
import os
import threading
from datetime import datetime

class GeotaggingService:
    """Handles drone telemetry logging and future geotagging for person detection."""
    
    def __init__(self, log_file="logs/telemetry_log.json"):
        self.log_file = log_file
        self.geotags_file = "logs/geotags.json"
        self._lock = threading.Lock()
        self.last_positions = [] 
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
        
        # Initialize files if they don't exist
        for f in [self.log_file, self.geotags_file]:
            if not os.path.exists(f):
                with open(f, 'w') as file:
                    json.dump([], file)

    def log_telemetry(self, lat, lon, alt):
        """Log current GPS coordinates with timestamp (Atomic Thread-Safe Write)."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "latitude": lat,
            "longitude": lon,
            "altitude": alt
        }
        
        with self._lock:
            try:
                data = []
                if os.path.exists(self.log_file):
                    with open(self.log_file, 'r') as f:
                        try:
                            data = json.load(f)
                            if not isinstance(data, list): data = []
                        except:
                            data = []
                
                data.append(entry)
                # Atomic-like write
                temp_file = self.log_file + ".tmp"
                with open(temp_file, 'w') as f:
                    json.dump(data, f, indent=4)
                os.replace(temp_file, self.log_file)
            except Exception as e:
                pass
        
        return entry

    def add_geotag(self, lat, lon, label="person"):
        """Save a geotagged event (Atomic Thread-Safe Write)."""
        THRESHOLD = 0.0002 # Increased radius to ~20m for disaster survey
        
        with self._lock:
            try:
                data = []
                if os.path.exists(self.geotags_file):
                    with open(self.geotags_file, 'r') as f:
                        try:
                            data = json.load(f)
                        except:
                            data = []
                
                # Redundancy check
                for tag in data:
                    if abs(tag['lat'] - lat) < THRESHOLD and abs(tag['lon'] - lon) < THRESHOLD:
                        return False
                
                new_tag = {
                    "timestamp": datetime.now().isoformat(),
                    "lat": lat,
                    "lon": lon,
                    "label": label
                }
                data.append(new_tag)
                
                temp_file = self.geotags_file + ".tmp"
                with open(temp_file, 'w') as f:
                    json.dump(data, f, indent=4)
                os.replace(temp_file, self.geotags_file)
                return True
            except Exception as e:
                return False
