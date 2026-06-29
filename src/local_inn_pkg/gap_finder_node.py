#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from ackermann_msgs.msg import AckermannDriveStamped
import numpy as np

class GapFinder(Node):
    def __init__(self):
        super().__init__('gap_finder_node')
        
        # Subs & Pubs
        self.scan_sub = self.create_subscription(LaserScan, '/scan', self.scan_callback, 1)
        self.drive_pub = self.create_publisher(AckermannDriveStamped, '/drive', 1)
        
        # Hyperparameters
        self.bubble_radius = 15      # Number of laser beams to zero out around the closest obstacle
        self.threshold_distance = 3.0 # Maximum distance to consider as a valid depth field
        self.max_ceiling = 5.0        # 👈 NEW: Hard cap distance to prevent leaking into empty map zones
        self.velocity = 1.5          # Safe validation speed (m/s)

    def scan_callback(self, msg):
        # 1. Preprocess ranges (filter out inf/nan)
        # 1. Preprocess ranges (filter out inf/nan)
        ranges = np.array(msg.ranges)
        ranges = np.nan_to_num(ranges, nan=0.0, posinf=msg.range_max, neginf=0.0)
        
        # Cap ranges slightly lower to keep it tight
        ranges[ranges > 4.0] = 4.0
        
        # 👈 FIX: Tighten look-window to a 60-degree forward cone (-30 to +30 degrees)
        # This completely hides side doors and room openings from the steering logic!
        min_idx, max_idx = 420, 660
        forward_ranges = ranges[min_idx:max_idx]
        
        if len(forward_ranges) == 0:
            return

        # 2. Find closest point and eliminate a "safety bubble" around it
        closest_idx = np.argmin(forward_ranges)
        start_bubble = max(0, closest_idx - self.bubble_radius)
        end_bubble = min(len(forward_ranges), closest_idx + self.bubble_radius)
        forward_ranges[start_bubble:end_bubble] = 0.0

        # 3. Find the deepest/largest remaining gap
        # 👈 FIX: Added (forward_ranges > 0) to ensure the safety bubble isn't tracked as a gap
        free_space = (forward_ranges > self.threshold_distance) & (forward_ranges > 0.0)
        
        # Find continuous blocks of True values
        gap_starts = np.where(diff(np.hstack(([False], free_space, [False]))))[0]
        
        if len(gap_starts) >= 2:
            # Find the longest gap sequence
            gap_lens = gap_starts[1::2] - gap_starts[::2]
            best_gap_idx = np.argmax(gap_lens)
            
            # Target the center of that chosen max gap
            gap_center = (gap_starts[::2][best_gap_idx] + gap_starts[1::2][best_gap_idx]) // 2
            chosen_beam_idx = gap_center + min_idx
        else:
            # Fallback to absolute max value if no clear threshold gap is parsed
            chosen_beam_idx = np.argmax(forward_ranges) + min_idx

        # 4. Calculate steering angle from the targeted beam index
        steering_angle = (chosen_beam_idx - (len(ranges) / 2)) * msg.angle_increment

        # 5. Publish Drive Command
        drive_msg = AckermannDriveStamped()
        drive_msg.header.stamp = self.get_clock().now().to_msg()
        drive_msg.drive.steering_angle = float(np.clip(steering_angle, -0.418, 0.418)) # Clip to ~24 degrees
        drive_msg.drive.speed = self.velocity
        self.drive_pub.publish(drive_msg)

def diff(a):
    return a[1:] != a[:-1]

def main(args=None):
    rclpy.init(args=args)
    node = GapFinder()
    print("Reactive Gap Finder Node Active. Driving vehicle...")
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Stop car on exit
        stop_msg = AckermannDriveStamped()
        node.drive_pub.publish(stop_msg)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
