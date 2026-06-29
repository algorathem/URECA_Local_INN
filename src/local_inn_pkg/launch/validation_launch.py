import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # 1. Path to the official F1TENTH Simulator Launch
    # Assumes f1tenth_gym_ros is built in the workspace
    f1tenth_gym_dir = get_package_share_directory('f1tenth_gym_ros')
    simulator_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(f1tenth_gym_dir, 'launch', 'gym_bridge_launch.py')
        )
    )

    # 2. Your Custom Trajectory Recorder Node
    recorder_node = Node(
        package='local_inn_pkg',
        executable='traj_record_node.py',
        name='trajectory_record_node',
        output='screen'
    )

    # 3. Your Local INN Neural Network Inference Node
    local_inn_node = Node(
        package='local_inn_pkg',
        executable='local_inn_node.py',
        name='local_inn_node',
        output='screen'
    )

    # 4. Your Custom Particle Filter Node
    particle_filter_node = Node(
        package='local_inn_pkg',
        executable='CustomParticleFilterNode.py',
        name='custom_particle_filter_node',
        output='screen'
    )

    # 5. Keyboard Teleoperation Node
    # prefix opens it in a fresh terminal window so keyboard inputs work seamlessly
    teleop_node = Node(
        package='f1tenth_gym_ros',
        executable='keyboard_teleop',
        name='keyboard_teleop_node',
        output='screen',
        prefix="xterm -e"  
    )

    return LaunchDescription([
        simulator_launch,
        recorder_node,
        local_inn_node,
        particle_filter_node,
        teleop_node
    ])
