from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='turtlesim',
            remappings=[
                ('/turtle1/cmd_vel', '/cmd_vel'),
            ],
        ),
        Node(
            package='turtle_driver',
            executable='driver',
            name='pose_to_odom',
        ),
    ])