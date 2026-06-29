from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # 1. Paths to your files
    f1_gym_dir = get_package_share_directory('f1tenth_gym_ros')
    map_yaml_file = '/home/leckkye-cin/f1_ws/src/f1tenth_gym_ros/maps/arc.yaml'

    # 2. Map Server Node
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        parameters=[{'yaml_filename': map_yaml_file}]
    )

    # 3. Lifecycle Manager (Automates the 'configure' and 'activate' steps)
    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager',
        parameters=[{'autostart': True, 'node_names': ['map_server']}]
    )

    # 4. Include the main Gym Bridge
    gym_bridge = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(f1_gym_dir, 'launch', 'gym_bridge_launch.py')
        )
    )

    return LaunchDescription([
        map_server,
        lifecycle_manager,
        gym_bridge
    ])