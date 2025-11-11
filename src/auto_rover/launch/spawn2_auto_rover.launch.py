# auto_rover/launch/farm_tb4.launch.py
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_auto_rover = get_package_share_directory('auto_rover')
    pkg_tb4_desc   = get_package_share_directory('turtlebot4_description')

    world = os.path.join(pkg_auto_rover, 'worlds', 'farm.world')
    urdf  = os.path.join(pkg_tb4_desc, 'urdf', 'standard', 'turtlebot4.urdf.xacro')

    # 1. Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r -v 4 {world}'}.items(),
    )

    # 2. Robot Description
    robot_desc = Command(['xacro ', urdf])
    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'use_sim_time': True, 'robot_description': robot_desc}],
        output='screen'
    )

    # 3. Bridge (No QoS warnings)
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/robot_description@std_msgs/msg/String@gz.msgs.StringMsg'],
        parameters=[{
            'use_sim_time': True,
            'qos_overrides./robot_description.durability': 'transient_local',
            'qos_overrides./robot_description.depth': 1
        }],
        output='screen'
    )

    # 4. Spawn on RED PAD
    spawn = TimerAction(
        period=10.0,
        actions=[Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                '-topic', '/robot_description',
                '-name', 'turtlebot4',
                '-x', '0', '-y', '0', '-z', '0.5'  # On top of red pad
            ],
            output='screen'
        )]
    )

    return LaunchDescription([gazebo, rsp, bridge, spawn])