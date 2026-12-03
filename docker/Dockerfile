# Reproducible environment for IR Group 12 parking trials:
# Ubuntu 24.04 + ROS 2 Jazzy + Gazebo Harmonic + ros_gz + slam_toolbox + NumPy.
# The image holds only the environment; scripts/docker_trial.sh mounts the repo, builds it and runs a trial.
#   docker build -t ir-group12-parking -f docker/Dockerfile .
FROM ros:jazzy-ros-base-noble

ENV DEBIAN_FRONTEND=noninteractive
# ros-jazzy-ros-gz pulls in Gazebo Harmonic (the gz-*-vendor packages) and the ROS-Gazebo bridge.
# libegl1 and libgl1-mesa-dri provide software OpenGL/EGL so the GPU lidar renders headless without a GPU.
RUN apt-get update && apt-get install -y --no-install-recommends \
        ros-jazzy-ros-gz \
        ros-jazzy-slam-toolbox \
        python3-numpy \
        python3-colcon-common-extensions \
        libegl1 \
        libgl1-mesa-dri \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ws
CMD ["bash"]
