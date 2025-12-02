# auto_rover/launch/farm_tb4_final.launch.py
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Your custom world
    world_path = os.path.join(
        get_package_share_directory('auto_rover'),
        'worlds',
        'farm.world'
    )

    # 1. Gazebo with your world
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': f'-r -v 4 {world_path}'
        }.items(),
    )

    # 2. OFFICIAL TurtleBot4 GZ bringup — DOES EVERYTHING
    turtlebot4_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('turtlebot4_gz_bringup'),
                'launch',
                'turtlebot4_gz.launch.py'
            )
        ),
        launch_arguments={
            'world': world_path,      # Uses same world
            'use_sim_time': 'true',
        }.items()
    )

    return LaunchDescription([
        gazebo,
        turtlebot4_bringup   # This loads diffdrive_controller ONCE
    ])