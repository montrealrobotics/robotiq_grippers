import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, SetEnvironmentVariable, RegisterEventHandler
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, Command, FindExecutable
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory


def launch_setup(context, *args, **kwargs):
    mesh_path = FindPackageShare('robotiq_description').perform(context)
    share_path = os.path.dirname(mesh_path)
    launch_rviz = LaunchConfiguration("launch_rviz")
    world_file = LaunchConfiguration('world_file')
    controllers_file = LaunchConfiguration("controllers_file")

    initial_joint_controllers = PathJoinSubstitution(
        [FindPackageShare('robotiq_gazebo'), "config", controllers_file]
    )
    
    rviz_config_file = PathJoinSubstitution(
        [FindPackageShare('robotiq_description'), "config", "robotiq_hande.rviz"]
    )

    robot_description_content = Command([
        PathJoinSubstitution([FindExecutable(name="xacro")]),
        " ",
        PathJoinSubstitution(
            [FindPackageShare('robotiq_description'),
            'urdf',
            'robotiq_hande_gripper.xacro'
        ]),
        " ",
        "simulation_controllers:=",
        initial_joint_controllers,
    ])

    robot_description = {'robot_description': ParameterValue(robot_description_content, value_type=str)}

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=["-d", rviz_config_file],
        condition=IfCondition(launch_rviz),
    )
    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
    )
    # Delay rviz start after `joint_state_broadcaster`
    delay_rviz_after_joint_state_broadcaster_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[rviz_node],
        ),
    )

    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="both",
        parameters=[{"use_sim_time": True}, robot_description],
    )

    gripper_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["robotiq_gripper_controller", "--controller-manager", "/controller_manager"],
    )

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
        robot_state_publisher_node,
        delay_rviz_after_joint_state_broadcaster_spawner,
        gz_spawn_entity,
        gz_launch_description_with_gui,
        joint_state_broadcaster_spawner,
        gripper_spawner,
    ]

def generate_launch_description():
    declared_arguments = [
        DeclareLaunchArgument(
            "launch_rviz",
            default_value="true",
            description="Launch RViz?"
        ),
        DeclareLaunchArgument(
            "controllers_file",
            default_value="robotiq_hande_gazebo_controllers.yaml",
            description="YAML file with the controllers configuration.",
        ),
        DeclareLaunchArgument(
                'world_file',
                default_value='empty.sdf',
                description='Gazebo world file (absolute path or filename from the gazebosim worlds collection) containing a custom world.',
        )
    ]
    return LaunchDescription(declared_arguments + [OpaqueFunction(function=launch_setup)])
