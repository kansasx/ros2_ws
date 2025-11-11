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
    #pkg_tb4_ctrl   = get_package_share_directory('turtlebot4_controller')

    world = os.path.join(pkg_auto_rover, 'worlds', 'farm.world')
    # Use CLEAN URDF: disable gazebo classic
    urdf = os.path.join(pkg_tb4_desc, 'urdf', 'standard', 'turtlebot4.urdf.xacro')
    ctrl_config = os.path.join(pkg_auto_rover, 'config', 'turtlebot4.yaml')

    # 1. Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r -v 4 {world}'}.items(),
    )

        # 2. Robot Description (NO gazebo classic plugins)
    robot_desc = Command([
        'xacro ', urdf,
        ' simulation:=gz',
        ' gz_classic:=false',
        ' ros2_control:=true',           # Enable ROS 2 control
        ' ros2_control_plugin:=gz',      # Use GZ plugin
        ' use_sim_time:=true'
    ])

    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'use_sim_time': True, 'robot_description': robot_desc}],
        output='screen'
    )

    # 3. Bridge
    bridges = Node(
    package='ros_gz_bridge',
    executable='parameter_bridge',
    arguments=[
        '/robot_description@std_msgs/msg/String@gz.msgs.StringMsg',
        '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',           # ← OFFICIAL
        '/odom@nav_msgs/msg/Odometry@gz.msgs.Odometry',
        '/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V'
    ],
    parameters=[{'use_sim_time': True}],
    output='screen'
    )

    # === FORCE ROS2 CONTROL PLUGIN LOADING ===
    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', '/robot_description',
            '-name', 'turtlebot4',
            '-z', '0.2',
            '-plugin', 'gz_ros2_control/GzSystem'
        ],
        output='screen'
    )

    # # 4. Spawn robot
    # spawn = TimerAction(
    #     period=12.0,  # Extra safe
    #     actions=[Node(
    #         package='ros_gz_sim',
    #         executable='create',
    #         arguments=[
    #             '-topic', '/robot_description',
    #             '-name', 'turtlebot4',
    #             '-x', '0', '-y', '0', '-z', '0.2'  # Slightly higher
    #         ],
    #         output='screen'
    #     )]
    # )

    # 4. Controller Manager
    controller_manager = TimerAction(
        period=14.0,
        actions=[Node(
            package='controller_manager',
            executable='ros2_control_node',
            parameters=[{'robot_description': robot_desc}, ctrl_config],
            output='screen'
        )]
    )

    controller = TimerAction(
        period=18.0,
        actions=[Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_drive_controller', '--controller-manager', '/controller_manager'],
        output='screen'
    )
            
        ]
    )


    return LaunchDescription([gazebo, rsp, bridges, spawn, 
                              controller_manager, controller])