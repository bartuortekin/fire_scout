"""Bring up FireScout simulation, localization, Nav2, and RViz."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def validate_inputs(context):
    required = ["map", "params_file"]

    if IfCondition(LaunchConfiguration("use_rviz")).evaluate(context):
        required.append("rviz_config")

    for name in required:
        path = Path(LaunchConfiguration(name).perform(context))

        if not path.is_file():
            raise FileNotFoundError(
                f"Missing {name}: {path}. "
                "Supply an existing file before launching."
            )

    return []


def generate_launch_description():

    package_share = Path(
        get_package_share_directory("firescout_navigation")
    )

    nav2_share = Path(
        get_package_share_directory("nav2_bringup")
    )

    # 1. Shared FireScout simulation
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(package_share / "launch" / "sim.launch.py")
        ),
        condition=IfCondition(
            LaunchConfiguration("launch_sim")
        ),
        launch_arguments={
            "sim_mode": LaunchConfiguration("sim_mode")
        }.items(),
    )

    # 2. Map Server, AMCL and Nav2
    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(nav2_share / "launch" / "bringup_launch.py")
        ),
        launch_arguments={
            "map": LaunchConfiguration("map"),
            "params_file": LaunchConfiguration("params_file"),
            "slam": "False",
            "use_localization": "True",
            "use_sim_time": "True",
            "autostart": "True",
            "use_composition": LaunchConfiguration("use_composition"),
            "use_keepout_zones": "False",
            "use_speed_zones": "False",
        }.items(),
    )

    # 3. RViz navigation interface
    rviz = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=[
            "-d", LaunchConfiguration("rviz_config")
        ],
        parameters=[
            {"use_sim_time": True}
        ],
        condition=IfCondition(
            LaunchConfiguration("use_rviz")
        ),
        output="screen",
    )

    # 4. Configurable launch arguments
    return LaunchDescription([

        DeclareLaunchArgument(
            "sim_mode",
            default_value="vm",
            choices=["vm", "native"],
            description="Gazebo rendering mode: vm or native",
        ),

        DeclareLaunchArgument(
            "launch_sim",
            default_value="true",
            description="Set false only if one compatible simulation is already running",
        ),

        DeclareLaunchArgument(
            "map",
            default_value=str(
                package_share / "maps" / "firescout_map.yaml"
            ),
            description="Absolute path to saved occupancy-grid YAML",
        ),

        DeclareLaunchArgument(
            "params_file",
            default_value=str(
                package_share / "config" / "nav2_params.yaml"
            ),
            description="FireScout navigation parameters",
        ),

        DeclareLaunchArgument(
            "use_rviz",
            default_value="true",
            description="Start RViz navigation view",
        ),

        DeclareLaunchArgument(
            "rviz_config",
            default_value=str(
                package_share / "rviz" / "navigation.rviz"
            ),
            description="RViz configuration path",
        ),

        DeclareLaunchArgument(
            "use_composition",
            default_value="false",
            description="Use composed Nav2 nodes instead of separate processes",
        ),

        OpaqueFunction(function=validate_inputs),

        sim,
        nav2,
        rviz,
    ])

