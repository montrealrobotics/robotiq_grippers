import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, Command, FindExecutable

from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def launch_setup(context, *args, **kwargs):
    mesh_path = FindPackageShare('robotiq_description').perform(context)

    share_path = os.path.dirname(mesh_path)
    paused = LaunchConfiguration('paused')
    debug = LaunchConfiguration('debug')
    gui = LaunchConfiguration('gui')
    rate = LaunchConfiguration('rate')
    world_file = LaunchConfiguration('world_file')

    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name="xacro")]),
        " ",
        PathJoinSubstitution(
            [FindPackageShare('robotiq_description'),
            'urdf',
            'robotiq_hande_gripper.xacro'
        ])
    ])

    robot_description = {'robot_description': ParameterValue(robot_description_content, value_type=str)}

    gz_spawn_entity = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=[
            "-string",
            robot_description_content,
            "-name",
            "hande",
        ],
    )
    gz_launch_description_with_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [FindPackageShare("ros_gz_sim"), "/launch/gz_sim.launch.py"]
        ),
        launch_arguments={"gz_args": [" -r -v 4 ", world_file]}.items(),
    )
    return [
        SetEnvironmentVariable(name='IGN_GAZEBO_RESOURCE_PATH', value=share_path),
        gz_spawn_entity,
        gz_launch_description_with_gui,
    ]

def generate_launch_description():
    declared_arguments = [
        DeclareLaunchArgument(
            'paused',
            default_value='false',
            description='Start Gazebo in paused state'
        ),
        DeclareLaunchArgument(
            'debug',
            default_value='false',
            description='Start Gazebo in debug mode'
        ),
        DeclareLaunchArgument(
            'gui',
            default_value='true',
            description='Start Gazebo with GUI'
        ),
        DeclareLaunchArgument(
            'rate',
            default_value='125',
            description='Update rate'
        ),
        DeclareLaunchArgument(
                'world_file',
                default_value='empty.sdf',
                description='Gazebo world file (absolute path or filename from the gazebosim worlds collection) containing a custom world.',
        )
    ]
    return LaunchDescription(declared_arguments + [OpaqueFunction(function=launch_setup)])
