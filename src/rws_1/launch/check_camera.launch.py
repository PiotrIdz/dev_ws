from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument, EmitEvent, IncludeLaunchDescription, RegisterEventHandler,
)
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('rws_1'))
    markers = str(share / 'worlds' / 'camera_markers.sdf')
    output = LaunchConfiguration('output')
    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(str(share / 'launch' / 'launch_sim.launch.py')),
        launch_arguments={
            'spawn_z': '0.0',
            'show_markers': 'true',
            'gz_extra_args': LaunchConfiguration('gz_extra_args'),
        }.items(),
    )
    check = Node(
        package='rws_1',
        executable='check_camera_projection.py',
        arguments=[markers, output],
        parameters=[{'use_sim_time': True}],
        output='screen',
    )
    return LaunchDescription([
        DeclareLaunchArgument('output', default_value='camera_projection.csv'),
        RegisterEventHandler(OnProcessExit(
            target_action=check,
            on_exit=[EmitEvent(event=Shutdown(reason='Koniec próby kamery'))],
        )),
        simulation,
        check,
    ])
