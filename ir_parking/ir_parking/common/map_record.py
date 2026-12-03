"""Save and load the robot's "map record": everything one space decision was made from.

Written by the supervisor node at the moment it assesses the spaces, as one
compressed NumPy file (map_record.npz):

    scan_poses        N x 3   lidar pose (x, y, yaw) of each scan in the SLAM map frame
    scan_ranges       N x B   the ranges of each scan (B beams)
    scan_angles       N x 4   angle_min, angle_increment, range_min, range_max of each scan
    survey_trace      M x 3   rear-axle SLAM poses along the survey (defines the aisle frame)
    assess_pose       3       rear-axle SLAM pose when the decision was made
    robot_along       1       that pose's distance along the aisle
    log_odds, hits, misses    the grid the robot actually decided on

The Tier 1 experiments rebuild the grid from the scans (optionally with seeded
pose and range noise) and re-run every decision method on it.
"""

import numpy as np


def save_map_record(path, record, grid):
    scans = record["scans"]
    np.savez_compressed(
        path,
        scan_poses=np.array([s[0] for s in scans], dtype=float).reshape(-1, 3),
        scan_ranges=np.array([s[1] for s in scans], dtype=np.float32),
        scan_angles=np.array([s[2:6] for s in scans], dtype=float).reshape(-1, 4),
        survey_trace=np.array(record["survey_trace"], dtype=float).reshape(-1, 3),
        assess_pose=np.array(record["assess_pose"], dtype=float),
        robot_along=np.array([record["robot_along"]], dtype=float),
        log_odds=grid.log_odds, hits=grid.hits, misses=grid.misses,
        grid_origin=grid.origin, grid_resolution=np.array([grid.resolution]),
    )


def load_map_record(path):
    with np.load(path) as data:
        return {key: data[key] for key in data.files}
