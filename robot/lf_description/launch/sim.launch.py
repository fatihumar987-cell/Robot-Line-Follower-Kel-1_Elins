from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('lf_description'))
    gz_share = Path(get_package_share_directory('ros_gz_sim'))
    urdf = share / 'urdf' / 'line_follower.urdf'
    world = share / 'worlds' / 'test.world.sdf'
    bridge = share / 'config' / 'bridge.yaml'
    return LaunchDescription([
        DeclareLaunchArgument('gz_args', default_value=f'-r "{world}"',
                              description='Gazebo arguments; use -s for server-only'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gz_share / 'launch' / 'gz_sim.launch.py')),
            launch_arguments={'gz_args': LaunchConfiguration('gz_args')}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf.read_text(), 'use_sim_time': True}],
             output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             parameters=[{'config_file': str(bridge), 'use_sim_time': True}],
             output='screen'),
        Node(package='ros_gz_sim', executable='create',
             arguments=['-world', 'lf_test', '-name', 'line_follower',
                        '-file', str(urdf), '-z', '0.01'],
             output='screen'),
    ])
