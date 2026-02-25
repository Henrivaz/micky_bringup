import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    bringup_share = get_package_share_directory("micky_bringup")
    description_share = get_package_share_directory("micky_description")

    use_simulation = LaunchConfiguration("use_simulation")

    declare_use_simulation = DeclareLaunchArgument(
        "use_simulation",
        default_value="true",
        description="Use simulation (true) or physical robot (false)",
    )

    declare_front_hokuyo_ip = DeclareLaunchArgument(
        "front_hokuyo_ip",
        default_value="192.168.0.10",
        description="Front Hokuyo IP address",
    )

    slam_params = os.path.join(bringup_share, "param", "slam_toolbox.yaml")
    rviz_config = os.path.join(description_share, "rviz", "micky.rviz")

    robot_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(description_share, "launch", "description.launch.py")
        ),
        launch_arguments={
            "use_gazebo": use_simulation,
            "use_sim_time": use_simulation,
            "jsp_gui": "false",
            "use_rviz": "true",
        }.items(),
    )

    front_hokuyo_node = Node(
        package="urg_node",
        executable="urg_node_driver",
        name="urg_node_front",
        output="screen",
        condition=UnlessCondition(use_simulation),
        parameters=[
            {
                "ip_address": LaunchConfiguration("front_hokuyo_ip"),
                "ip_port": 10940,
                "laser_frame_id": "hokuyo_front_link",
            }
        ],
        remappings=[("scan", "/laser_scan_front")],
    )

    slam_toolbox_node = Node(
        package="slam_toolbox",
        executable="sync_slam_toolbox_node",
        name="slam_toolbox",
        output="screen",
        parameters=[{"use_sim_time": use_simulation}, slam_params],
    )

    lifecycle_manager_node = Node(
        package="nav2_lifecycle_manager",
        executable="lifecycle_manager",
        name="lifecycle_manager_slam",
        output="screen",
        parameters=[
            {
                "use_sim_time": use_simulation,
                "autostart": True,
                "node_names": ["slam_toolbox"],
            }
        ],
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        arguments=["-d", rviz_config],
        parameters=[{"use_sim_time": use_simulation}],
    )

    return LaunchDescription([
        declare_use_simulation,
        declare_front_hokuyo_ip,
        robot_launch,
        front_hokuyo_node,
        slam_toolbox_node,
        lifecycle_manager_node,
        rviz_node,
    ])
