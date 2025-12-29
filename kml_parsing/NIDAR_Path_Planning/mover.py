from shapely.geometry import Polygon, LineString, Point
from GPS_to_XY import gps_to_xy, xy_to_gps
from calSwath_SP import calculate_pass_spacing
from utils.logger import MissionLogger
import numpy as np

def smooth_path(coords, iterations=2):
    """Chaikin curve smoothing"""
    for _ in range(iterations):
        new_coords = []
        for i in range(len(coords) - 1):
            p0 = np.array(coords[i])
            p1 = np.array(coords[i + 1])
            q = 0.75 * p0 + 0.25 * p1
            r = 0.25 * p0 + 0.75 * p1
            new_coords.extend([tuple(q), tuple(r)])
        new_coords.append(new_coords[0]) 
        coords = new_coords
    return coords

def downsample(coords, step=5.0):
    sampled = [coords[0]]
    acc = 0.0
    for i in range(1, len(coords)):
        p0 = np.array(coords[i-1])
        p1 = np.array(coords[i])
        acc += np.linalg.norm(p1 - p0)
        if acc >= step:
            sampled.append(tuple(p1))
            acc = 0.0
    return sampled

def reorder_ring(coords, start_point):
    """Reorder ring coordinates to start from the point closest to start_point."""
    best_dist = float('inf')
    best_idx = 0
    
    p_ref = np.array(start_point)
    for i, p in enumerate(coords):
        dist = np.linalg.norm(np.array(p) - p_ref)
        if dist < best_dist:
            best_dist = dist
            best_idx = i
            
    # Reorder and ensure closed loop
    ordered = coords[best_idx:] + coords[:best_idx]
    if ordered[0] != ordered[-1]:
        ordered.append(ordered[0])
    return ordered

def generate_curved_center_coverage(boundary_gps, altitude_m):
    ref_lat, ref_lon = boundary_gps[0]

    boundary_xy = [gps_to_xy(lat, lon, ref_lat, ref_lon)
                   for lat, lon in boundary_gps]

    polygon = Polygon(boundary_xy)

    # Maintain high overlap for tight circles
    # Calculate spacing based on FOV and altitude
    _, pass_spacing = calculate_pass_spacing(
        altitude_m=altitude_m,
        fov_deg=65.0, 
        overlap=0.60
    )
    
    # Adaptive Downsampling to stay within command limits
    # Smaller steps for small areas, larger steps for vast regions
    step_m = 20.0 
    if polygon.area > 0.0001: step_m = 35.0
    if polygon.area > 0.001:  step_m = 65.0

    waypoints = []
    current = polygon
    last_point_xy = boundary_xy[0]

    # SIGNIFICANTLY REDUCED MIN_LOOP_AREA to scout all the way to the center
    # This prevents the 'hole' in the middle shown in the image
    MIN_LOOP_AREA = (pass_spacing * 0.5) ** 2

    while not current.is_empty and current.area > MIN_LOOP_AREA:
        # Get exterior coordinates
        ring = list(current.exterior.coords)
        
        # Optimization: Start next ring from closest point to minimize transition jump
        ring = reorder_ring(ring, last_point_xy)

        # Smooth and downsample (Adaptive step)
        smooth_ring = smooth_path(ring, iterations=1)
        smooth_ring = downsample(smooth_ring, step=step_m)

        for x, y in smooth_ring:
            lat, lon = xy_to_gps(x, y, ref_lat, ref_lon)
            cell = (int(x // 25), int(y // 25))
            waypoints.append((lat, lon, altitude_m, cell))
            last_point_xy = (x, y)

        # Shrink the polygon
        current = current.buffer(-pass_spacing)

    # ADD FINAL CENTER POINT to ensure 100% coverage
    if not current.is_empty:
        cx, cy = current.centroid.x, current.centroid.y
        lat, lon = xy_to_gps(cx, cy, ref_lat, ref_lon)
        waypoints.append((lat, lon, altitude_m, (int(cx//25), int(cy//25))))

    # Add entry point explicitly if mission list is empty
    if not waypoints:
        entry_x, entry_y = boundary_xy[0]
        entry_lat, entry_lon = xy_to_gps(entry_x, entry_y, ref_lat, ref_lon)
        waypoints.insert(0, (entry_lat, entry_lon, altitude_m))

    return waypoints
