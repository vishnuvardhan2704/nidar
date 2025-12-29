"""
Geotagging Integration Guide for ML Models
==========================================

To integrate your custom ML model (e.g., YOLO, PyTorch, etc.), replace the 
`PersonSimulator` with your actual inference logic.

Below is an example of how to wrap your model.
"""

class MyMLModel:
    def __init__(self, model_path="my_model.pt"):
        # self.model = load_model(model_path)
        print(f"ML Model loaded from {model_path}")

    def detect_humans(self, image_frame):
        """
        Process an image frame and return a list of detections.
        Each detection should have a normalized coordinate that we can 
        cross-reference with telemetry.
        """
        # results = self.model(image_frame)
        # For now, we simulate a detection
        return [{"class": "person", "confidence": 0.95}]

# --- INTEGRATION STEP ---
# In mission_control.py, we have already set up a background thread.
# It currently calls: 
#    detected_people = self.person_sim.check_detection(loc.lat, loc.lon, loc.alt)
#
# To bridge your ML model:
# 1. Capture the camera frame in the thread.
# 2. Run your model: detections = my_ml_model.detect_humans(frame)
# 3. If detection found: self.geotag_service.add_geotag(loc.lat, loc.lon)
