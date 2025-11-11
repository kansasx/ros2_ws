from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Paths
    pkg_auto_rover = get_package_share_directory('auto_rover')
    pkg_tb4_desc = get_package_share_directory('turtlebot4_description')


    world_path = os.path.join(pkg_auto_rover, 'worlds', 'farm.world')
    urdf_path = os.path.join(pkg_tb4_desc, 'urdf', 'standard', 'turtlebot4.urdf.xacro')

    # Launch Gazebo with your world
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': f'-r -v 4 {world_path}'
        }.items(),
    )

    # Publish robot description
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'use_sim_time': True,
            'robot_description': Command(['xacro ', urdf_path])
        }],
        output='screen'
    )

    # Spawn TurtleBot4 in Gazebo (after a short delay)
    spawn_turtlebot = TimerAction(
        period=2.0,  # wait 2 seconds for Gazebo to be ready
        actions=[Node(
            package='ros_gz_sim',
            executable='create',
            arguments=[
                '-name', 'turtlebot4',
                '-topic', 'robot_description',
                '-x', '0', '-y', '0', '-z', '0.1'
            ],
            output='screen'
        )]
    )

    bridges = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/robot_description@std_msgs/msg/String@gz.msgs.StringMsg',
                   '/diff_drive_controller/cmd_vel@geometry_msgs/msg/TwistStamped@gz.msgs.Twist',
                    '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry'],
        parameters=[{
            'use_sim_time': True,
            'qos_overrides./robot_description.durability': 'transient_local',
            'qos_overrides./robot_description.depth': 1
        }],
        output='screen'
    )

    return LaunchDescription([
        gz_sim,
        robot_state_publisher,
        spawn_turtlebot
    ])

