import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import IfElseSubstitution, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory('rws_1')
    gui_config = os.path.join(share, 'config', 'gazebo_gui.config')
    gz_share = get_package_share_directory('ros_gz_sim')
    world = LaunchConfiguration('world')
    gz_extra_args = LaunchConfiguration('gz_extra_args')
    spawn_z = LaunchConfiguration('spawn_z')
    show_markers = LaunchConfiguration('show_markers')
    center_marker = LaunchConfiguration('center_marker')
    pilot = LaunchConfiguration('camera_pilot')
    marker = LaunchConfiguration('marker')
    overlay_mode = LaunchConfiguration('overlay_mode')
    marker_model = os.path.join(share, 'worlds', 'camera_markers.sdf')
    sim_time = {'use_sim_time': True}

    rsp = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(share, 'launch', 'rsp.launch.py')),
        launch_arguments={'use_sim_time': 'true',
                          'pod_scale': LaunchConfiguration('pod_scale')}.items(),
    )
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(gz_share, 'launch', 'gz_sim.launch.py')),
        launch_arguments={
            'gz_args': ['-r -v4 --gui-config "', gui_config, '" ', gz_extra_args, ' "', world, '"'],
            'on_exit_shutdown': 'true',
        }.items(),
    )
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'rws_1', '-z', spawn_z],
        output='screen',
    )
    spawn_markers = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', 'default', '-file', marker_model,
            '-name', 'camera_markers',
        ],
        condition=IfCondition(show_markers),
    )
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': os.path.join(share, 'config', 'gz_bridge.yaml')}],
    )
    controllers = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'joint_state_broadcaster',
            'rws_trajectory_controller',
            '--controller-manager-timeout', '30',
        ],
        output='screen',
    )
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value=os.path.join(share, 'worlds', 'empty.world')),
        DeclareLaunchArgument('spawn_z', default_value='0.1'),
        DeclareLaunchArgument('camera_pilot', default_value='false'),
        DeclareLaunchArgument('center_marker', default_value='false'),
        DeclareLaunchArgument('show_markers', default_value=center_marker),
        DeclareLaunchArgument(
            'overlay_mode', default_value='center', choices=['center', 'geometry', 'gravity'],
        ),
        DeclareLaunchArgument('marker', default_value='near', choices=['near', 'middle', 'far']),
        SetEnvironmentVariable(
            'RWS_TRIAL_TARGET', marker, condition=IfCondition(show_markers),
        ),
        DeclareLaunchArgument('pod_scale', default_value='1.0', choices=['1.0', '2.0']),
        DeclareLaunchArgument('time_to_goal', default_value='1.5'),
        DeclareLaunchArgument('gz_extra_args', default_value='--render-engine-gui ogre'),
        rsp,
        gazebo,
        spawn_entity,
        spawn_markers,
        bridge,
        controllers,
        Node(
            package='rws_1', executable='camera_preview.py', condition=UnlessCondition(pilot),
            parameters=[sim_time, {
                'overlay_mode': overlay_mode, 'marker': marker, 'marker_model': marker_model,
                'spawn_z': ParameterValue(spawn_z, value_type=float),
            }],
        ),
        Node(
            package='rws_ballistics', executable='aim_from_point', parameters=[sim_time],
            condition=UnlessCondition(center_marker),
        ),
        Node(
            package='rws_1', executable='center_camera.py',
            parameters=[sim_time, {'marker': marker}],
            condition=IfCondition(IfElseSubstitution(pilot, 'false', center_marker)),
        ),
        Node(
            package='rws_control', executable='gimbal_controller',
            parameters=[sim_time, {'time_to_goal': ParameterValue(
                LaunchConfiguration('time_to_goal'), value_type=float,
            ), 'min_delta_rad': ParameterValue(
                IfElseSubstitution(center_marker, '0.001', '0.01'), value_type=float,
            )}],
        ),
    ])
