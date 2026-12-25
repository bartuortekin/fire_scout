"""Mapping mode: world + robot (sim.launch.py) + SLAM Toolbox + RViz.

Drive the robot from a second terminal with teleop_twist_keyboard, then save the
map with nav2_map_server's map_saver_cli (see docs/FINAL_MAPPING.md).
"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('firescout_navigation'))
    slam_share = Path(get_package_share_directory('slam_toolbox'))

    sim_mode = LaunchConfiguration('sim_mode')
    use_rviz = LaunchConfiguration('use_rviz')

    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(share / 'launch' / 'sim.launch.py')),
        launch_arguments={'sim_mode': sim_mode}.items(),
    )

    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(slam_share / 'launch' / 'online_async_launch.py')),
        launch_arguments={
            'slam_params_file': str(share / 'config' / 'slam_params.yaml'),
            'use_sim_time': 'true',
        }.items(),
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', str(share / 'rviz' / 'mapping.rviz')],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(use_rviz),
        output='screen',
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'sim_mode', default_value='vm', choices=['vm', 'native'],
            description='vm: split Gazebo rendering, native: standard Gazebo'),
        DeclareLaunchArgument(
            'use_rviz', default_value='true', description='Start RViz with the mapping view'),
        simulation,
        slam,
        rviz,
    ])
