# auto_rover/launch/farm_tb4_final.launch.py
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import subprocess

def generate_launch_description():
    # Fixed paths
    world = f"{get_package_share_directory('auto_rover')}/worlds/farm.world"
    xacro_file = f"{get_package_share_directory('turtlebot4_description')}/urdf/standard/turtlebot4.urdf.xacro"
    control_yaml = "/opt/ros/jazzy/share/irobot_create_control/config/control.yaml"

    # This line is the ONLY one that guarantees xacro receives the config file
    cmd = [
        'xacro', xacro_file,
        'simulation:=gz',
        'gazebo:=ignition',
        'ros2_control:=true',
        'ros2_control_plugin:=gz',
        f'ros2_control_config_file:={control_yaml}'
    ]
    robot_description = subprocess.check_output(cmd).decode('utf-8')

    # Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            f"{get_package_share_directory('ros_gz_sim')}/launch/gz_sim.launch.py"
        ),
        launch_arguments={'gz_args': f'-r {world} -v4'}.items()
    )

    return LaunchDescription([
        # SetEnvironmentVariable REMOVED — you already have it in ~/.bashrc

        gazebo,

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[
                {'use_sim_time': True},
                {'robot_description': robot_description},
                {'controller_manager/auto_start': True}
            ]
        ),

        Node(
            package='ros_gz_sim',
            executable='create',
            output='screen',
            arguments=[
                '-topic', 'robot_description',
                '-name', 'turtlebot4',
                '-z', '0.25'
            ]
        )
    ])