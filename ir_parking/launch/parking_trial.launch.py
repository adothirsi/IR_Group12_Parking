"""Run one headless parking trial: Gazebo + bridge + slam_toolbox + our supervisor + the evaluator.

    ros2 launch ir_parking parking_trial.launch.py scene_dir:=<generated scene> output_dir:=<run folder>

The scene folder comes from ``ros2 run ir_parking generate_scene`` (scripts/run_trial.sh does both).
The trial ends when the evaluator has written result.json.
"""

import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, EmitEvent, ExecuteProcess, IncludeLaunchDescription,
                            OpaqueFunction, RegisterEventHandler, SetEnvironmentVariable)
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from ir_parking.common.config import load_config


def setup(context):
    share = Path(get_package_share_directory("ir_parking"))
    scene = Path(LaunchConfiguration("scene_dir").perform(context)).resolve()
    output = Path(LaunchConfiguration("output_dir").perform(context)).resolve()
    gui = LaunchConfiguration("gui").perform(context).lower() == "true"
    decision_method = LaunchConfiguration("decision_method").perform(context)
    lidar = load_config("robot")["lidar_mount_m"]
    sim = {"use_sim_time": True}

    gazebo_command = ["gz", "sim", "-r", str(scene / "world.sdf")]
    if not gui:
        gazebo_command[2:2] = ["-s", "--headless-rendering"]
    resource_path = os.pathsep.join(filter(None, [str(share / "models"), os.environ.get("GZ_SIM_RESOURCE_PATH", "")]))

    evaluator = Node(package="ir_parking", executable="evaluator_node", name="parking_evaluator", output="screen",
                     parameters=[sim, {"ground_truth_file": str(scene / "ground_truth.json"),
                                       "output_dir": str(output)}])
    return [
        SetEnvironmentVariable("GZ_SIM_RESOURCE_PATH", resource_path),
        ExecuteProcess(cmd=gazebo_command, output="log", name="gazebo"),
        Node(package="ros_gz_bridge", executable="parameter_bridge", name="bridge", output="log",
             parameters=[{"config_file": str(share / "config" / "bridge.yaml")}]),
        Node(package="tf2_ros", executable="static_transform_publisher", name="lidar_mount", output="log",
             parameters=[sim],
             arguments=["--x", str(lidar[0]), "--y", str(lidar[1]), "--z", str(lidar[2]),
                        "--frame-id", "rear_axle", "--child-frame-id", "lidar_link"]),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(Path(get_package_share_directory("slam_toolbox"))
                                              / "launch" / "online_async_launch.py")),
            launch_arguments={"use_sim_time": "true",
                              "slam_params_file": str(share / "config" / "slam_toolbox.yaml")}.items()),
        Node(package="ir_parking", executable="supervisor_node", name="parking_supervisor", output="screen",
             parameters=[sim, {"output_dir": str(output), "decision_method": decision_method}]),
        evaluator,
        RegisterEventHandler(OnProcessExit(target_action=evaluator, on_exit=[EmitEvent(event=Shutdown())])),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("scene_dir", description="Folder with world.sdf and ground_truth.json"),
        DeclareLaunchArgument("output_dir", description="Folder for this trial's logs and result.json"),
        DeclareLaunchArgument("gui", default_value="false", description="Show the Gazebo GUI (demo recordings only)"),
        DeclareLaunchArgument("decision_method", default_value="",
                              description="Method that drives (baseline, manoeuvre_aware, uncertainty_aware); "
                                          "empty = config/control.json. All three are always logged."),
        OpaqueFunction(function=setup),
    ])
