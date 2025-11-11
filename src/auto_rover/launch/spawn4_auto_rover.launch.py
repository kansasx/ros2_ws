# auto_rover/launch/farm_tb4.launch.py
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_auto_rover = get_package_share_directory('auto_rover')
    pkg_tb4_desc = get_package_share_directory('turtlebot4_description')

    world = os.path.join(pkg_auto_rover, 'worlds', 'farm.world')
    xacro_path = os.path.join(pkg_tb4_desc, 'urdf', 'standard', 'turtlebot4.urdf.xacro')
    control_yaml = '/opt/ros/jazzy/share/irobot_create_control/config/control.yaml'


    import subprocess
    robot_description = subprocess.check_output([
        'xacro', xacro_path,
        'simulation:=gz',
        'gazebo:=ignition',
        'ros2_control:=true',
        'ros2_control_plugin:=gz',
        f'ros2_control_config_file:={control_yaml}'
    ]).decode()
    
    # Correct xacro arguments for Ignition Gazebo
    # robot_description = Command([
    #     'xacro ', xacro_path,
    #     ' simulation:=gz',
    #     ' gazebo:=ignition',      # This enables the gz_ros2_control plugin
    #     ' ros2_control:=true',
    #     ' ros2_control_plugin:=gz',
    #     ' ros2_control_config_file:=/opt/ros/jazzy/share/irobot_create_control/config/control.yaml'
    # ])

    return LaunchDescription([

        ExecuteProcess(
            cmd=['gz', 'sim', '-r', world],
            output='screen'
        ),

        # 2. Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'use_sim_time': True,
                'robot_description': robot_description,
                'controller_manager/auto_start': True
            }],
            output='screen'
        ),

        # 3. Spawn robot (NO -plugin, NO bridge, NO ros2_control_node!)
        Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                '-topic', 'robot_description',
                '-name', 'turtlebot4',
                '-z', '0.25'
            ],
            output='screen'
        ),
    ])