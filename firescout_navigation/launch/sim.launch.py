"""Shared FireScout final simulation: Gazebo world + robot + bridge + robot_state_publisher.

No RViz here; mapping.launch.py and navigation.launch.py include this file.

  ros2 launch firescout_navigation sim.launch.py                       # VM (default)
  ros2 launch firescout_navigation sim.launch.py sim_mode:=native
  ros2 launch firescout_navigation sim.launch.py x:=-4.8 y:=0.0 yaw:=0.0

Including it from another launch file:
  IncludeLaunchDescription(
      PythonLaunchDescriptionSource(
          os.path.join(get_package_share_directory('firescout_navigation'),
                       'launch', 'sim.launch.py')),
      launch_arguments={'sim_mode': LaunchConfiguration('sim_mode')}.items())
"""

from pathlib import Path
import subprocess

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    OpaqueFunction,
    RegisterEventHandler,
    TimerAction,
)
from launch.event_handlers import OnProcessStart
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

WORLD_NAME = 'firescout_nav_world'  # must match <world name> in the SDF
ROBOT_NAME = 'firescout_fs01'

# Agreed start pose (west end of the corridor, facing east).
DEFAULT_X = '-4.8'
DEFAULT_Y = '0.0'
DEFAULT_YAW = '0.0'


def start_sim(context):
    sim_mode = LaunchConfiguration('sim_mode').perform(context)
    x = LaunchConfiguration('x').perform(context)
    y = LaunchConfiguration('y').perform(context)
    yaw = LaunchConfiguration('yaw').perform(context)

    nav_share = Path(get_package_share_directory('firescout_navigation'))
    robot_share = Path(get_package_share_directory('firescout_fs01'))

    world_file = nav_share / 'worlds' / f'{WORLD_NAME}.sdf'
    bridge_file = nav_share / 'config' / 'bridge_final.yaml'
    xacro_file = robot_share / 'urdf' / 'firescout.urdf.xacro'

    robot_description = subprocess.check_output(['xacro', str(xacro_file)], text=True)

    # base_link -> wheels/sensors TFs (on /tf and /tf_static).
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
        output='screen',
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': str(bridge_file), 'use_sim_time': True}],
        output='screen',
    )

    robot_spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', WORLD_NAME,
            '-name', ROBOT_NAME,
            '-string', robot_description,
            '-x', x, '-y', y, '-z', '0.05', '-Y', yaw,
        ],
        parameters=[{'use_sim_time': True}],
        output='screen',
    )

    if sim_mode == 'vm':
        # Same split server/GUI rendering that was validated on VMware in the midterm.
        gazebo = ExecuteProcess(
            cmd=['gz', 'sim', '-v', '4', '-r', '-s',
                 '--render-engine-server', 'ogre2', str(world_file)],
            additional_env={'LIBGL_ALWAYS_SOFTWARE': '1'},
            output='screen',
        )
        gui = TimerAction(
            period=3.0,
            actions=[ExecuteProcess(
                cmd=['gz', 'sim', '-g', '--render-engine-gui', 'ogre'],
                output='screen',
            )],
        )
    else:
        gazebo = ExecuteProcess(
            cmd=['gz', 'sim', '-v', '4', '-r', str(world_file)],
            output='screen',
        )
        gui = None  # native: server and GUI start together

    # Give Gazebo time to load the world before spawning the robot.
    spawn_handler = RegisterEventHandler(
        OnProcessStart(
            target_action=gazebo,
            on_start=[TimerAction(period=8.0, actions=[robot_spawn])],
        )
    )

    actions = [spawn_handler, gazebo, bridge, robot_state_publisher]
    if gui is not None:
        actions.append(gui)
    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'sim_mode', default_value='vm', choices=['vm', 'native'],
            description='vm: software-rendered split Gazebo (VMware), native: standard Gazebo'),
        DeclareLaunchArgument('x', default_value=DEFAULT_X, description='Spawn x [m]'),
        DeclareLaunchArgument('y', default_value=DEFAULT_Y, description='Spawn y [m]'),
        DeclareLaunchArgument('yaw', default_value=DEFAULT_YAW, description='Spawn yaw [rad]'),
        OpaqueFunction(function=start_sim),
    ])
