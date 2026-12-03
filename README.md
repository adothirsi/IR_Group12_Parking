# SLAM-Based Autonomous Parking for a Mobile Robot in Unmarked Environments

Intelligent Robotics, Group 12.

A simulated car-like robot (ROS 2 Jazzy, Gazebo Harmonic, 2D lidar, wheel odometry, Ackermann steering)
maps an unknown, unmarked parking area, infers candidate parking spaces from its own map, decides whether each
space is usable, and reverse-parks perpendicular.

**Research question.** Does checking both the final parking placement *and* the reverse-entry manoeuvre
feasibility give more reliable parking-space decisions than checking the final placement alone?

**Extension (lecturer feedback).** A third, uncertainty-aware assessment grows its safety margins with pose
uncertainty and with how well each boundary and corner of a space was observed. It is compared alongside the
other two, not instead of them.

## Where we are

This first version contains the shared structure that every part builds on:

- the ROS 2 package (`ir_parking/`: `package.xml`, `setup.py`, launch file for one headless trial);
- shared helpers in `ir_parking/ir_parking/common/` (2D geometry, config loading, vehicle size, aisle frame,
  map record);
- the experiment settings (`ir_parking/config/experiments.json`) and a test that every parameter has a unit and
  a reason;
- a Docker image definition (`docker/Dockerfile`: ROS 2 Jazzy, Gazebo Harmonic, ros_gz, slam_toolbox).

## What each member adds next

| Order | Member | Part | Folder |
|---|---|---|---|
| 1 | Abdullah Alqadi | robot sensor and control interfaces; parameterised scene generation | `wp1_simulation/` |
| 2 | Yu Chang | localisation and mapping, with module tests and pose/map error | `wp5_mapping/` |
| 3 | Rohan Harvey | reverse manoeuvre planning; swept-path collision checks | `wp3_manoeuvre/` |
| 4 | Jenusan Ayathurai | candidate target poses; footprint/clearance assessment; accept/reject decisions | `wp2_space_assessment/` |
| 5 | Abdirahman Hirsi | repeatable trial and metric-logging scripts; reference cases; comparison results | `wp4_evaluation/` |
| 6 | Yikun Yang | trajectory tracking; motion-state transitions; obstacle-triggered stopping | `wp6_control/` |

Folders are under `ir_parking/ir_parking/`. The order follows the dependencies: the planner uses the map, the
decisions use the map and the planner, and the supervisor in part 6 runs the whole mission.

## Then

1. Fix the success tolerances and safety margins before any experiment.
2. Evaluation: compare final-placement-only, manoeuvre-aware and uncertainty-aware assessment on the same maps,
   scenes and starts. Scenarios: aligned, inward-angled, irregular gap, protruding corner, restricted turning
   room, partially observed, plus near-boundary cases. Measures: unsafe acceptance, unnecessary rejection,
   parking completion, contacts, minimum clearance, final pose error, manoeuvre time.
3. Documentation, results and the report.

## Running the tests

```bash
PYTHONPATH=ir_parking:. python3 -m unittest discover -s tests -t .
```
