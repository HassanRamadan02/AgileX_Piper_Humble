import os
from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    urdf_path = get_package_share_path('piper_description') / 'urdf/piper_description.urdf'
    rviz_config = os.path.join(os.path.dirname(__file__), '..', 'rviz', 'master_slave.rviz')
    robot_description = ParameterValue(Command(['xacro ', str(urdf_path)]), value_type=str)

    master_rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        namespace='master',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'frame_prefix': 'master/',
        }],
        remappings=[
            ('joint_states', '/master/joint_states'),
        ],
    )

    slave_rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        namespace='slave',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'frame_prefix': 'slave/',
        }],
        remappings=[
            ('joint_states', '/slave/joint_states'),
        ],
    )

    master_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='world_to_master_tf',
        arguments=['0', '0.35', '0', '0', '0', '0', 'world', 'master/base_link'],
    )

    slave_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='world_to_slave_tf',
        arguments=['0', '-0.35', '0', '0', '0', '0', 'world', 'slave/base_link'],
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
    )

    return LaunchDescription([
        master_tf,
        slave_tf,
        master_rsp,
        slave_rsp,
        rviz_node,
    ])
