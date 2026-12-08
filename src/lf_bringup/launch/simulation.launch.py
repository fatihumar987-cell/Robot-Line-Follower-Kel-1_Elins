import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.actions import SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def simulation(context):
    model = Path(get_package_share_directory('lf_description'))
    track_package = Path(get_package_share_directory('lf_world'))
    track = LaunchConfiguration('track').perform(context)
    world = LaunchConfiguration('world').perform(context)
    if not world:
        world = str(track_package / 'worlds' / f'{track}.world.sdf')
    resource_paths = [str(model.parent), str(track_package.parent),
                      os.environ.get('GAZEBO_MODEL_PATH', '')]
    pose = {name: LaunchConfiguration(name) for name in ('gui', 'x', 'y', 'yaw')}
    return [
        SetEnvironmentVariable('GAZEBO_MODEL_PATH', os.pathsep.join(filter(None, resource_paths))),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(model / 'launch' / 'map.launch.py')),
            launch_arguments={'world': world, **pose}.items()),
        Node(package='lf_control', executable='line_follower', output='screen',
             parameters=[{'forward_speed': ParameterValue(LaunchConfiguration('speed'),
                                                          value_type=float)}]),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('track', default_value='oval', choices=['oval', 'segitiga', 'chicane'],
                              description='Pilihan sirkuit.'),
        DeclareLaunchArgument('world', default_value='', description='Opsional, world SDF sendiri.'),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        DeclareLaunchArgument('speed', default_value='0.25', description='Target maju 0.0–0.5 m/s.'),
        OpaqueFunction(function=simulation),
    ])
