"""The aisle the robot surveyed, as a straight line fitted to its own SLAM poses.

Aisle coordinates: ``along`` is the distance along the driving direction,
``lateral`` is the signed distance to the left of the line. A parking row on the
right has negative lateral values (side = -1); on the left, positive (side = +1).
The line comes only from where the robot drove, never from the scene layout.
"""

import math
from dataclasses import dataclass

import numpy as np

from .geometry import Pose2D


@dataclass(frozen=True)
class AisleFrame:
    origin_x: float
    origin_y: float
    heading: float      # direction of travel along the aisle, radians

    @classmethod
    def fit_to_trace(cls, poses):
        """Least-squares line through the survey poses (principal direction of their positions)."""
        points = np.array([(p.x, p.y) for p in poses], dtype=float)
        centre = points.mean(axis=0)
        _, _, vt = np.linalg.svd(points - centre)
        direction = vt[0]
        travel = points[-1] - points[0]
        if direction @ travel < 0:          # point the line the way the robot drove
            direction = -direction
        start_along = (points[0] - centre) @ direction
        origin = centre + start_along * direction
        return cls(float(origin[0]), float(origin[1]), math.atan2(direction[1], direction[0]))

    def to_aisle(self, points):
        """World Nx2 points -> Nx2 (along, lateral)."""
        points = np.asarray(points, dtype=float).reshape(-1, 2)
        dx, dy = points[:, 0] - self.origin_x, points[:, 1] - self.origin_y
        c, s = math.cos(self.heading), math.sin(self.heading)
        return np.column_stack((c * dx + s * dy, -s * dx + c * dy))

    def to_world(self, along, lateral):
        c, s = math.cos(self.heading), math.sin(self.heading)
        return (self.origin_x + c * along - s * lateral, self.origin_y + s * along + c * lateral)

    def pose(self, along, lateral, relative_yaw):
        """World pose at aisle coordinates, with heading measured from the aisle direction."""
        x, y = self.to_world(along, lateral)
        return Pose2D(x, y, self.heading + relative_yaw)
