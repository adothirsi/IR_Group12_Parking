"""The robot's size as used by every decision module, read from config/robot.json."""

from dataclasses import dataclass

from .config import load_config


@dataclass(frozen=True)
class VehicleGeometry:
    wheelbase: float          # m, rear axle to front axle
    max_steer: float          # rad, steering limit
    back: float               # m, rear edge of body from rear axle (negative)
    front: float              # m, front edge of body from rear axle
    body_half_width: float    # m, half width when parked (wheels straight)
    moving_half_width: float  # m, half width while driving (tyres may be turned)

    @classmethod
    def from_config(cls, robot=None):
        robot = robot or load_config("robot")
        return cls(wheelbase=robot["wheelbase_m"], max_steer=robot["max_steering_angle_rad"],
                   back=robot["body_back_m"], front=robot["body_front_m"],
                   body_half_width=robot["body_width_m"] / 2,
                   moving_half_width=robot["moving_width_m"] / 2)

    @property
    def length(self):
        return self.front - self.back
