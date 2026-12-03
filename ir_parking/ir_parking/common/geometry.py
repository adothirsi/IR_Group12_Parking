"""Small 2D geometry helpers shared by all work packages.

Poses are (x, y, yaw) in metres and radians. The robot's reference point is the
centre of the rear axle, because a car-like robot's rear axle moves without
sideways slip; this keeps the motion model simple (lecture S2).
"""

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Pose2D:
    x: float
    y: float
    yaw: float

    def as_tuple(self):
        return (self.x, self.y, self.yaw)


def wrap_angle(angle):
    """Wrap an angle (or array of angles) to the interval [-pi, pi)."""
    return (angle + math.pi) % (2 * math.pi) - math.pi


def to_world(pose, local_points):
    """Transform Nx2 points given in the pose's frame into the world frame."""
    points = np.asarray(local_points, dtype=float).reshape(-1, 2)
    c, s = math.cos(pose.yaw), math.sin(pose.yaw)
    return np.column_stack((pose.x + c * points[:, 0] - s * points[:, 1],
                            pose.y + s * points[:, 0] + c * points[:, 1]))


def to_local(pose, world_points):
    """Transform Nx2 world points into the pose's frame (x forward, y left)."""
    points = np.asarray(world_points, dtype=float).reshape(-1, 2)
    dx, dy = points[:, 0] - pose.x, points[:, 1] - pose.y
    c, s = math.cos(pose.yaw), math.sin(pose.yaw)
    return np.column_stack((c * dx + s * dy, -s * dx + c * dy))


def compose(a, b):
    """Pose b expressed in a's frame, returned in the world frame (a * b)."""
    c, s = math.cos(a.yaw), math.sin(a.yaw)
    return Pose2D(a.x + c * b.x - s * b.y, a.y + s * b.x + c * b.y, wrap_angle(a.yaw + b.yaw))


def inverse(pose):
    c, s = math.cos(pose.yaw), math.sin(pose.yaw)
    return Pose2D(-c * pose.x - s * pose.y, s * pose.x - c * pose.y, wrap_angle(-pose.yaw))


def rectangle_corners(pose, back, front, half_width):
    """Corners of a rectangle that spans [back, front] along the pose heading and +-half_width across it."""
    local = [(back, -half_width), (front, -half_width), (front, half_width), (back, half_width)]
    return to_world(pose, local)


def points_in_rectangle(points, pose, back, front, half_width):
    """Boolean mask of the Nx2 points that lie inside the oriented rectangle."""
    local = to_local(pose, points)
    return ((local[:, 0] >= back) & (local[:, 0] <= front) & (np.abs(local[:, 1]) <= half_width))
