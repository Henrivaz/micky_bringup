import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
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

    declare_rear_hokuyo_ip = DeclareLaunchArgument(
        "rear_hokuyo_ip",
        default_value="192.168.0.11",
        description="Rear Hokuyo IP address",
    )

    robot_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("micky_description"),
                "launch",
                "description.launch.py",
            )
        ),
        launch_arguments={
            "use_gazebo": use_simulation,
            "use_sim_time": use_simulation,
            "jsp_gui": "false",
            "use_rviz": "false",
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

    rear_hokuyo_node = Node(
        package="urg_node",
        executable="urg_node_driver",
        name="urg_node_rear",
        output="screen",
        condition=UnlessCondition(use_simulation),
        parameters=[
            {
                "ip_address": LaunchConfiguration("rear_hokuyo_ip"),
                "ip_port": 10940,
                "laser_frame_id": "hokuyo_rear_link",
            }
        ],
        remappings=[("scan", "/laser_scan_rear")],
    )

    return LaunchDescription([
        declare_use_simulation,
        declare_front_hokuyo_ip,
        declare_rear_hokuyo_ip,
        robot_launch,
        front_hokuyo_node,
        rear_hokuyo_node,
    ])
