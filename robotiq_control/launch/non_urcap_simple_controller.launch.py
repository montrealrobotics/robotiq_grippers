
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration


def generate_launch_description():


    return LaunchDescription([
        DeclareLaunchArgument(
            'robot_ip',
            default_value='192.168.1.102',
            description='Robot IP'
        ),

        Node(
            package='robotiq_control',
            executable='robotic_urcap_ctrl_py3.py',
            name='robotic_urcap_ctrl_py3',
            output='screen',
            parameters=[{'robot_ip': LaunchConfiguration('robot_ip')}]
        ),
    ])
