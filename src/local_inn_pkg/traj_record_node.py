#!/usr/bin/env python3

import threading  # Required for thread-safe buffer appending
import numpy as np
from scipy.spatial.transform import Rotation
import rclpy
import os
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from nav_msgs.msg import Odometry


class TrajectoryRecord(Node):

    def __init__(self):
        super().__init__('trajectory_record_node')

        # Create a Mutex Lock to handle multi-threaded 250 Hz callback streams safely
        self.lock = threading.Lock()

        # --- FIX: Completely Isolated Tracking Structures ---
        self.actual_record = {'time_stamp': [], 'state': []}    # Ground truth simulation path
        self.local_inn_record = {'time_stamp': [], 'state': []} # Isolated Local INN predictions
        self.pf_record = {'time_stamp': [], 'state': []}        # Isolated PF predictions
        self.scan_record = {'time_stamp': [], 'scan': []}        # LiDAR log storage

        # --- Subscriptions ---
        # Ground Truth absolute position tracked directly from clean simulation odometry
        self.odom_sub = self.create_subscription(
            Odometry, 'ego_racecar/odom', self.actual_odom_callback, 1)

        self.local_inn_sub = self.create_subscription(
            PoseStamped, '/local_inn/pose', self.local_inn_callback, 1)

        self.particle_filter_sub = self.create_subscription(
            PoseStamped, '/pf/viz/inferred_pose', self.particle_filter_callback, 1)

        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 1)

    def _parse_pose(self, pos, orient):
        """Helper matrix processing tool extracting [x, y, yaw] cleanly."""
        state = np.zeros(3)
        state[0] = pos.x
        state[1] = pos.y
        state[2] = Rotation.from_quat([orient.x, orient.y, orient.z, orient.w]).as_euler('zxy', degrees=False)[0]
        if state[2] < 0:
            state[2] += np.pi * 2
        return state

    def actual_odom_callback(self, msg):
        time_stamp = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        state = self._parse_pose(msg.pose.pose.position, msg.pose.pose.orientation)
        
        with self.lock:
            self.actual_record['time_stamp'].append(time_stamp)
            self.actual_record['state'].append(state)

    def local_inn_callback(self, msg):
        time_stamp = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        state = self._parse_pose(msg.pose.position, msg.pose.orientation)
        
        # FIX: Mutex protected appending exclusively to its own dictionary
        with self.lock:
            self.local_inn_record['time_stamp'].append(time_stamp)
            self.local_inn_record['state'].append(state)

    def particle_filter_callback(self, msg):
        time_stamp = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        state = self._parse_pose(msg.pose.position, msg.pose.orientation)
        
        # FIX: Mutex protected appending exclusively to its own dictionary
        with self.lock:
            self.pf_record['time_stamp'].append(time_stamp)
            self.pf_record['state'].append(state)

    def scan_callback(self, msg):
        scan = np.array(msg.ranges)[np.arange(0, 1080, 4)]
        scan[scan == 0.001] = 0.0  # Safe cleanup step
        time_stamp = msg.header.stamp.sec + msg.header.stamp.nanosec / 1e9
        
        with self.lock:
            self.scan_record['time_stamp'].append(time_stamp)
            self.scan_record['scan'].append(scan)


def main(args=None):
    rclpy.init(args=args)
    save_dir = 'data_collected_raw'
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        print(f"[Init] Created target collection directory: ./{save_dir}")
    node = TrajectoryRecord()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # FIX: Code block ensures saving executes cleanly on any termination sequence
        print("\n[Saving] Writing un-degraded, separate trajectory files out...")
        np.savez_compressed(os.path.join(save_dir, 'actual_pose_record'), actual_record=node.actual_record)
        np.savez_compressed(os.path.join(save_dir, 'local_inn_record'), local_inn_record=node.local_inn_record)
        np.savez_compressed(os.path.join(save_dir, 'pf_record'), pf_record=node.pf_record)
        np.savez_compressed(os.path.join(save_dir, 'scan_record'), scan_record=node.scan_record)
        print("[Success] Logging complete. Data separation successful.")

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
