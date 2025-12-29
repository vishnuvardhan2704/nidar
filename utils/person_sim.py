import json
import random
import math
from utils.logger import MissionLogger

class PersonSimulator:
    """Simulates people on the ground for testing detection and geotagging."""
    
    def __init__(self, boundary_gps, num_people=5):
        self.people = []
        if boundary_gps:
            self._generate_random_people(boundary_gps, num_people)
            
    def _generate_random_people(self, boundary, num):
        """Place random 'people' within the AOI boundary."""
        min_lat = min(p[0] for p in boundary)
        max_lat = max(p[0] for p in boundary)
        min_lon = min(p[1] for p in boundary)
        max_lon = max(p[1] for p in boundary)
        
        for i in range(num):
            self.people.append({
                "id": i,
                "lat": random.uniform(min_lat, max_lat),
                "lon": random.uniform(min_lon, max_lon)
            })
        MissionLogger.info(f"Simulated {num} people placed in the survey area.")

    def check_detection(self, drone_lat, drone_lon, drone_alt):
        """
        Simulate a camera 'seeing' people.
        Detection range depends on altitude (higher alt = wider FOV but less detail).
        We'll use a fixed 20m detection radius for this sim.
        """
        detected = []
        DETECTION_RADIUS_M = 20.0 
        
        for person in self.people:
            dist = self._get_distance(drone_lat, drone_lon, person['lat'], person['lon'])
            if dist < DETECTION_RADIUS_M:
                detected.append(person)
        return detected

    def _get_distance(self, lat1, lon1, lat2, lon2):
        R = 6371000
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2-lat1)
        dlambda = math.radians(lon2-lon1)
        a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1-a))
